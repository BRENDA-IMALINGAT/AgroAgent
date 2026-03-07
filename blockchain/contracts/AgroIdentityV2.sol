// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@openzeppelin/contracts/access/AccessControl.sol";
import "@openzeppelin/contracts/utils/Pausable.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

/**
 * @title AgroIdentity
 * @dev Comprehensive farmer identity and reputation system for AgroAgent Uganda
 */
contract AgroIdentity is AccessControl, Pausable, ReentrancyGuard {
    bytes32 public constant TRUST_AGENT_ROLE = keccak256("TRUST_AGENT_ROLE");
    bytes32 public constant SENTINEL_AGENT_ROLE = keccak256("SENTINEL_AGENT_ROLE");
    
    struct Farmer {
        string did;                     // Decentralized Identity
        string location;                // Farm location (GPS coordinates)
        uint256 farmSize;              // Farm size in hectares
        uint256 creditScore;           // Trust score (0-1000)
        uint256 successfulTrades;      // Number of completed transactions
        uint256 totalVolume;           // Total volume traded (in wei)
        uint256 carbonCredits;         // Carbon credits earned
        bool isVerified;               // KYC verification status
        bool isActive;                 // Account status
        uint256 registrationTime;     // Registration timestamp
        string[] certifications;      // Organic, FairTrade, etc.
        string[] cropSpecialties;     // Main crops grown
    }

    struct Reputation {
        uint256 deliveryScore;         // Delivery reliability (0-100)
        uint256 qualityScore;         // Quality consistency (0-100)
        uint256 communicationScore;   // Responsiveness (0-100)
        uint256 disputeCount;         // Number of disputes
        uint256 lastUpdated;          // Last score update time
    }

    mapping(address => Farmer) public farmers;
    mapping(address => Reputation) public reputations;
    mapping(address => mapping(string => bool)) public hasCertification;
    
    // Events
    event FarmerRegistered(address indexed farmer, string did, string location);
    event CreditScoreUpdated(address indexed farmer, uint256 newScore);
    event CertificationAdded(address indexed farmer, string certification);
    event FarmerVerified(address indexed farmer);
    event ReputationUpdated(address indexed farmer, uint256 delivery, uint256 quality, uint256 communication);
    event CarbonCreditsAwarded(address indexed farmer, uint256 amount);

    constructor() {
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(TRUST_AGENT_ROLE, msg.sender);
        _grantRole(SENTINEL_AGENT_ROLE, msg.sender);
    }

    /**
     * @dev Register a new farmer with comprehensive profile
     */
    function registerFarmer(
        string memory _did,
        string memory _location,
        uint256 _farmSize,
        string[] memory _cropSpecialties
    ) external whenNotPaused {
        require(!farmers[msg.sender].isActive, "Already registered");
        require(bytes(_did).length > 0, "DID required");
        require(bytes(_location).length > 0, "Location required");
        require(_farmSize > 0, "Farm size required");

        farmers[msg.sender] = Farmer({
            did: _did,
            location: _location,
            farmSize: _farmSize,
            creditScore: 500, // Starting credit score
            successfulTrades: 0,
            totalVolume: 0,
            carbonCredits: 0,
            isVerified: false,
            isActive: true,
            registrationTime: block.timestamp,
            certifications: new string[](0),
            cropSpecialties: _cropSpecialties
        });

        reputations[msg.sender] = Reputation({
            deliveryScore: 100,     // Start with perfect scores
            qualityScore: 100,
            communicationScore: 100,
            disputeCount: 0,
            lastUpdated: block.timestamp
        });

        emit FarmerRegistered(msg.sender, _did, _location);
    }

    /**
     * @dev Verify farmer KYC status (Trust Agent only)
     */
    function verifyFarmer(address _farmer) external onlyRole(TRUST_AGENT_ROLE) {
        require(farmers[_farmer].isActive, "Farmer not found");
        farmers[_farmer].isVerified = true;
        farmers[_farmer].creditScore += 50; // Bonus for verification
        emit FarmerVerified(_farmer);
    }

    /**
     * @dev Add certification to farmer (verified entities only)
     */
    function addCertification(address _farmer, string memory _certification) 
        external onlyRole(TRUST_AGENT_ROLE) {
        require(farmers[_farmer].isActive, "Farmer not found");
        require(!hasCertification[_farmer][_certification], "Already certified");
        
        farmers[_farmer].certifications.push(_certification);
        hasCertification[_farmer][_certification] = true;
        
        emit CertificationAdded(_farmer, _certification);
    }

    /**
     * @dev Record successful transaction (Trust Agent only)
     */
    function recordSuccessfulTransaction(address _farmer, uint256 _volume) 
        external onlyRole(TRUST_AGENT_ROLE) {
        require(farmers[_farmer].isActive, "Farmer not found");
        
        farmers[_farmer].successfulTrades++;
        farmers[_farmer].totalVolume += _volume;
        
        // Dynamic credit score calculation
        uint256 bonus = _calculateCreditBonus(_farmer, _volume);
        farmers[_farmer].creditScore = _min(farmers[_farmer].creditScore + bonus, 1000);
        
        emit CreditScoreUpdated(_farmer, farmers[_farmer].creditScore);
    }

    /**
     * @dev Update reputation scores (Sentinel Agent only)
     */
    function updateReputation(
        address _farmer,
        uint256 _deliveryScore,
        uint256 _qualityScore,
        uint256 _communicationScore
    ) external onlyRole(SENTINEL_AGENT_ROLE) {
        require(farmers[_farmer].isActive, "Farmer not found");
        require(_deliveryScore <= 100 && _qualityScore <= 100 && _communicationScore <= 100, "Invalid scores");
        
        Reputation storage rep = reputations[_farmer];
        
        // Calculate weighted average with previous scores
        rep.deliveryScore = _weightedAverage(rep.deliveryScore, _deliveryScore);
        rep.qualityScore = _weightedAverage(rep.qualityScore, _qualityScore);
        rep.communicationScore = _weightedAverage(rep.communicationScore, _communicationScore);
        rep.lastUpdated = block.timestamp;
        
        emit ReputationUpdated(_farmer, rep.deliveryScore, rep.qualityScore, rep.communicationScore);
    }

    /**
     * @dev Award carbon credits (Impact Agent only)
     */
    function awardCarbonCredits(address _farmer, uint256 _amount) 
        external onlyRole(TRUST_AGENT_ROLE) {
        require(farmers[_farmer].isActive, "Farmer not found");
        farmers[_farmer].carbonCredits += _amount;
        emit CarbonCreditsAwarded(_farmer, _amount);
    }

    /**
     * @dev Get comprehensive farmer profile
     */
    function getFarmerProfile(address _farmer) external view returns (
        Farmer memory farmer,
        Reputation memory reputation
    ) {
        return (farmers[_farmer], reputations[_farmer]);
    }

    /**
     * @dev Get farmer's overall trust score (combines credit score and reputation)
     */
    function getTrustScore(address _farmer) external view returns (uint256) {
        if (!farmers[_farmer].isActive) return 0;
        
        Farmer memory farmer = farmers[_farmer];
        Reputation memory rep = reputations[_farmer];
        
        // Weighted trust score calculation
        uint256 creditWeight = 40;
        uint256 reputationWeight = 60;
        
        uint256 avgReputation = (rep.deliveryScore + rep.qualityScore + rep.communicationScore) / 3;
        uint256 trustScore = (farmer.creditScore * creditWeight + avgReputation * reputationWeight) / 100;
        
        // Penalties for disputes
        if (rep.disputeCount > 0) {
            trustScore = trustScore > (rep.disputeCount * 10) ? trustScore - (rep.disputeCount * 10) : 0;
        }
        
        // Verification bonus
        if (farmer.isVerified) {
            trustScore = _min(trustScore + 25, 1000);
        }
        
        return trustScore;
    }

    // Internal helper functions
    function _calculateCreditBonus(address _farmer, uint256 _volume) internal view returns (uint256) {
        Farmer memory farmer = farmers[_farmer];
        uint256 baseBonus = 5;
        
        // Volume bonus (larger transactions = higher bonus)
        uint256 volumeBonus = _volume / 1 ether; // 1 bonus point per ETH traded
        
        // Experience bonus (more trades = higher bonus)
        uint256 experienceBonus = farmer.successfulTrades / 10;
        
        return baseBonus + _min(volumeBonus, 15) + _min(experienceBonus, 10);
    }

    function _weightedAverage(uint256 _current, uint256 _new) internal pure returns (uint256) {
        return (_current * 70 + _new * 30) / 100;
    }

    function _min(uint256 a, uint256 b) internal pure returns (uint256) {
        return a < b ? a : b;
    }

    // Admin functions
    function pause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _pause();
    }

    function unpause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _unpause();
    }

    function grantTrustAgentRole(address _agent) external onlyRole(DEFAULT_ADMIN_ROLE) {
        _grantRole(TRUST_AGENT_ROLE, _agent);
    }

    function grantSentinelAgentRole(address _agent) external onlyRole(DEFAULT_ADMIN_ROLE) {
        _grantRole(SENTINEL_AGENT_ROLE, _agent);
    }
}