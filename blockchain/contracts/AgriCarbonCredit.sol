// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/AccessControl.sol";
import "@openzeppelin/contracts/utils/Pausable.sol";

interface IAgroIdentity {
    function farmers(address) external view returns (
        string memory did,
        string memory location,
        uint256 farmSize,
        uint256 creditScore,
        uint256 successfulTrades,
        uint256 totalVolume,
        uint256 carbonCredits,
        bool isVerified,
        bool isActive,
        uint256 registrationTime
    );
}

/**
 * @title AgriCarbonCredit
 * @dev Carbon credits token for sustainable farming practices in Uganda
 */
contract AgriCarbonCredit is ERC20, AccessControl, Pausable {
    bytes32 public constant IMPACT_AGENT_ROLE = keccak256("IMPACT_AGENT_ROLE");
    bytes32 public constant VERIFIER_ROLE = keccak256("VERIFIER_ROLE");
    
    struct CarbonProject {
        address farmer;
        string projectType;      // "agroforestry", "regenerative", "organic", etc.
        uint256 farmArea;        // in hectares
        uint256 estimatedCredits; // Expected annual credits
        uint256 startDate;
        uint256 duration;        // in years
        bool verified;
        bool active;
        string methodology;      // Carbon calculation methodology
        string location;         // GPS coordinates
        uint256 totalIssued;     // Total credits issued for this project
    }

    struct CreditIssuance {
        uint256 projectId;
        uint256 amount;
        uint256 issuanceDate;
        address verifier;
        string evidenceHash;     // IPFS hash of verification documents
        uint256 monitoringPeriod; // Which period this covers
    }

    struct Methodology {
        string name;
        uint256 creditsPerHectarePerYear; // Base rate
        bool active;
        string description;
        uint256 minFarmSize;     // Minimum farm size for eligibility
    }

    // State variables
    IAgroIdentity public identityContract;
    uint256 public projectCounter;
    uint256 public issuanceCounter;
    uint256 public methodologyCounter;
    
    uint256 public constant DECIMALS_FACTOR = 1e6; // 6 decimal places for fractions
    uint256 public tradingFeeRate = 25; // 2.5% trading fee
    
    mapping(uint256 => CarbonProject) public projects;
    mapping(uint256 => CreditIssuance) public issuances;
    mapping(uint256 => Methodology) public methodologies;
    mapping(address => uint256[]) public farmerProjects;
    mapping(uint256 => uint256[]) public projectIssuances;
    mapping(address => mapping(address => uint256)) public allowedTraders;
    
    // Events
    event ProjectRegistered(uint256 indexed projectId, address indexed farmer, string projectType);
    event ProjectVerified(uint256 indexed projectId, address verifier);
    event CreditsIssued(uint256 indexed projectId, uint256 amount, address indexed farmer);
    event CreditsTraded(address indexed from, address indexed to, uint256 amount, uint256 price);
    event MethodologyAdded(uint256 indexed methodologyId, string name);
    event ProjectRetired(uint256 indexed projectId);

    constructor(address _identityContract) ERC20("AgriCarbon Uganda", "ACU") {
        identityContract = IAgroIdentity(_identityContract);
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(IMPACT_AGENT_ROLE, msg.sender);
        _grantRole(VERIFIER_ROLE, msg.sender);
        
        // Add default methodologies
        _addMethodology("Agroforestry", 8 * DECIMALS_FACTOR, "Tree planting on farmland", 1);
        _addMethodology("Regenerative Agriculture", 5 * DECIMALS_FACTOR, "Soil carbon sequestration", 2);
        _addMethodology("Organic Farming", 3 * DECIMALS_FACTOR, "Chemical-free farming", 1);
    }

    /**
     * @dev Register a new carbon project
     */
    function registerProject(
        string memory _projectType,
        uint256 _methodologyId,
        uint256 _duration,
        string memory _location
    ) external whenNotPaused returns (uint256) {
        // Get farmer details from identity contract
        (,, uint256 farmSize,,,,, bool isVerified, bool isActive,) = identityContract.farmers(msg.sender);
        
        require(isActive, "Farmer not registered");
        require(isVerified, "Farmer not verified");
        require(farmSize > 0, "Invalid farm size");
        require(_duration > 0 && _duration <= 30, "Invalid duration");
        
        Methodology memory methodology = methodologies[_methodologyId];
        require(methodology.active, "Methodology not active");
        require(farmSize >= methodology.minFarmSize, "Farm too small for methodology");
        
        projectCounter++;
        
        uint256 estimatedCredits = (farmSize * methodology.creditsPerHectarePerYear * _duration) / DECIMALS_FACTOR;
        
        projects[projectCounter] = CarbonProject({
            farmer: msg.sender,
            projectType: _projectType,
            farmArea: farmSize,
            estimatedCredits: estimatedCredits,
            startDate: block.timestamp,
            duration: _duration,
            verified: false,
            active: true,
            methodology: methodology.name,
            location: _location,
            totalIssued: 0
        });
        
        farmerProjects[msg.sender].push(projectCounter);
        
        emit ProjectRegistered(projectCounter, msg.sender, _projectType);
        return projectCounter;
    }

    /**
     * @dev Verify a carbon project (Verifier only)
     */
    function verifyProject(uint256 _projectId) external onlyRole(VERIFIER_ROLE) {
        CarbonProject storage project = projects[_projectId];
        require(project.active, "Project not active");
        require(!project.verified, "Already verified");
        
        project.verified = true;
        
        emit ProjectVerified(_projectId, msg.sender);
    }

    /**
     * @dev Issue carbon credits for a verified project (Impact Agent only)
     */
    function issueCredits(
        uint256 _projectId,
        uint256 _amount,
        string memory _evidenceHash,
        uint256 _monitoringPeriod
    ) external onlyRole(IMPACT_AGENT_ROLE) {
        CarbonProject storage project = projects[_projectId];
        require(project.verified && project.active, "Project not verified or inactive");
        require(_amount > 0, "Invalid amount");
        require(project.totalIssued + _amount <= project.estimatedCredits, "Exceeds project capacity");
        
        issuanceCounter++;
        
        issuances[issuanceCounter] = CreditIssuance({
            projectId: _projectId,
            amount: _amount,
            issuanceDate: block.timestamp,
            verifier: msg.sender,
            evidenceHash: _evidenceHash,
            monitoringPeriod: _monitoringPeriod
        });
        
        project.totalIssued += _amount;
        projectIssuances[_projectId].push(issuanceCounter);
        
        // Mint credits to farmer
        _mint(project.farmer, _amount);
        
        emit CreditsIssued(_projectId, _amount, project.farmer);
    }

    /**
     * @dev Trade carbon credits with built-in marketplace
     */
    function tradeCredits(
        address _to,
        uint256 _amount,
        uint256 _pricePerCredit
    ) external whenNotPaused returns (bool) {
        require(balanceOf(msg.sender) >= _amount, "Insufficient credits");
        require(_to != msg.sender, "Cannot trade with yourself");
        
        uint256 totalPrice = _amount * _pricePerCredit;
        uint256 tradingFee = (totalPrice * tradingFeeRate) / 1000;
        uint256 sellerAmount = totalPrice - tradingFee;
        
        // Transfer credits
        _transfer(msg.sender, _to, _amount);
        
        // Handle payment (simplified - in practice would use a payment token)
        payable(msg.sender).transfer(sellerAmount);
        
        emit CreditsTraded(msg.sender, _to, _amount, _pricePerCredit);
        return true;
    }

    /**
     * @dev Retire carbon credits (removes from circulation)
     */
    function retireCredits(uint256 _amount, string memory _retirementReason) external {
        require(balanceOf(msg.sender) >= _amount, "Insufficient credits");
        
        _burn(msg.sender, _amount);
        
        // Could emit retirement event with reason
    }

    /**
     * @dev Add new methodology (Admin only)
     */
    function addMethodology(
        string memory _name,
        uint256 _creditsPerHectarePerYear,
        string memory _description,
        uint256 _minFarmSize
    ) external onlyRole(DEFAULT_ADMIN_ROLE) {
        _addMethodology(_name, _creditsPerHectarePerYear, _description, _minFarmSize);
    }

    function _addMethodology(
        string memory _name,
        uint256 _creditsPerHectarePerYear,
        string memory _description,
        uint256 _minFarmSize
    ) internal {
        methodologyCounter++;
        
        methodologies[methodologyCounter] = Methodology({
            name: _name,
            creditsPerHectarePerYear: _creditsPerHectarePerYear,
            active: true,
            description: _description,
            minFarmSize: _minFarmSize
        });
        
        emit MethodologyAdded(methodologyCounter, _name);
    }

    /**
     * @dev Get project details with issuance history
     */
    function getProjectDetails(uint256 _projectId) external view returns (
        CarbonProject memory project,
        uint256[] memory issuanceIds,
        uint256 totalCreditsIssued
    ) {
        project = projects[_projectId];
        issuanceIds = projectIssuances[_projectId];
        totalCreditsIssued = project.totalIssued;
        return (project, issuanceIds, totalCreditsIssued);
    }

    /**
     * @dev Get farmer's projects
     */
    function getFarmerProjects(address _farmer) external view returns (uint256[] memory) {
        return farmerProjects[_farmer];
    }

    /**
     * @dev Calculate potential credits for a farm
     */
    function calculatePotentialCredits(
        uint256 _farmSize,
        uint256 _methodologyId,
        uint256 _years
    ) external view returns (uint256) {
        Methodology memory methodology = methodologies[_methodologyId];
        require(methodology.active, "Invalid methodology");
        require(_farmSize >= methodology.minFarmSize, "Farm too small");
        
        return (_farmSize * methodology.creditsPerHectarePerYear * _years) / DECIMALS_FACTOR;
    }

    /**
     * @dev Get environmental impact statistics
     */
    function getImpactStats() external view returns (
        uint256 totalProjects,
        uint256 totalCreditsIssued,
        uint256 totalFarmersParticipating
    ) {
        totalProjects = projectCounter;
        totalCreditsIssued = totalSupply();
        
        // Count unique farmers (simplified)
        uint256 uniqueFarmers = 0;
        for (uint256 i = 1; i <= projectCounter; i++) {
            if (projects[i].active) {
                uniqueFarmers++;
            }
        }
        totalFarmersParticipating = uniqueFarmers;
    }

    // Override decimals to show up to 6 decimal places
    function decimals() public pure override returns (uint8) {
        return 6;
    }

    // Admin functions
    function pause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _pause();
    }

    function unpause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _unpause();
    }

    function updateTradingFee(uint256 _newRate) external onlyRole(DEFAULT_ADMIN_ROLE) {
        require(_newRate <= 100, "Fee too high"); // Max 10%
        tradingFeeRate = _newRate;
    }

    function withdrawFees() external onlyRole(DEFAULT_ADMIN_ROLE) {
        payable(msg.sender).transfer(address(this).balance);
    }

    // Override transfer functions to include trading logic during pause
    function transfer(address to, uint256 amount) public override whenNotPaused returns (bool) {
        return super.transfer(to, amount);
    }

    function transferFrom(address from, address to, uint256 amount) public override whenNotPaused returns (bool) {
        return super.transferFrom(from, to, amount);
    }
}