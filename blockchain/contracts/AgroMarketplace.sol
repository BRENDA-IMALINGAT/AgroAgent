// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@openzeppelin/contracts/access/AccessControl.sol";
import "@openzeppelin/contracts/utils/Pausable.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

interface IAgroIdentity {
    function getTrustScore(address _farmer) external view returns (uint256);
    function recordSuccessfulTransaction(address _farmer, uint256 _volume) external;
}

/**
 * @title AgroMarketplace & Escrow
 * @dev Comprehensive crop trading and escrow system for AgroAgent Uganda
 */
contract AgroMarketplace is AccessControl, Pausable, ReentrancyGuard {
    bytes32 public constant TRUST_AGENT_ROLE = keccak256("TRUST_AGENT_ROLE");
    bytes32 public constant SENTINEL_AGENT_ROLE = keccak256("SENTINEL_AGENT_ROLE");
    bytes32 public constant BROKER_AGENT_ROLE = keccak256("BROKER_AGENT_ROLE");

    enum TradeState { LISTED, NEGOTIATING, ESCROWED, IN_TRANSIT, DELIVERED, COMPLETED, CANCELLED, DISPUTED }
    enum DisputeStatus { NONE, QUALITY, DELIVERY, PAYMENT, RESOLVED }

    struct CropListing {
        address farmer;
        string cropType;
        uint256 quantity;        // in kg
        uint256 pricePerKg;     // in wei
        uint256 harvestDate;
        uint256 expiryDate;
        string quality;         // Grade A, B, C
        string location;        // GPS coordinates
        bool organic;           // Organic certification
        TradeState state;
        uint256 listedAt;
        string imageHash;       // IPFS hash of crop images
    }

    struct TradeAgreement {
        uint256 listingId;
        address buyer;
        address farmer;
        uint256 agreedPrice;    // Total price
        uint256 quantity;       // Actual quantity being bought
        uint256 deliveryDate;
        uint256 escrowAmount;   // Total amount in escrow
        uint256 qualityDeposit; // Additional deposit for quality assurance
        TradeState state;
        uint256 createdAt;
        string deliveryLocation;
        string terms;           // Additional contract terms
    }

    struct QualityAssessment {
        address assessor;       // Sentinel agent or inspector
        uint256 qualityScore;   // 0-100
        string notes;
        string evidenceHash;    // IPFS hash of evidence
        uint256 timestamp;
        bool approved;
    }

    struct Dispute {
        address complainant;
        address defendant;
        DisputeStatus reason;
        string description;
        uint256 amount;         // Disputed amount
        address arbitrator;
        bool resolved;
        address winner;
        uint256 createdAt;
        uint256 resolvedAt;
    }

    // State variables
    IAgroIdentity public identityContract;
    uint256 public listingCounter;
    uint256 public tradeCounter;
    uint256 public disputeCounter;
    
    uint256 public platformFeeRate = 25; // 2.5%
    uint256 public escrowTimeLimit = 30 days;
    uint256 public qualityDepositRate = 100; // 10%
    
    mapping(uint256 => CropListing) public listings;
    mapping(uint256 => TradeAgreement) public trades;
    mapping(uint256 => QualityAssessment) public qualityAssessments;
    mapping(uint256 => Dispute) public disputes;
    mapping(uint256 => mapping(address => uint256)) public offers; // listingId => buyer => offer
    mapping(address => uint256[]) public farmerListings;
    mapping(address => uint256[]) public buyerTrades;
    
    // Events
    event CropListed(uint256 indexed listingId, address indexed farmer, string cropType, uint256 quantity);
    event OfferMade(uint256 indexed listingId, address indexed buyer, uint256 amount);
    event TradeCreated(uint256 indexed tradeId, uint256 indexed listingId, address buyer, uint256 amount);
    event EscrowDeposited(uint256 indexed tradeId, uint256 amount);
    event QualityAssessed(uint256 indexed tradeId, uint256 score, address assessor);
    event PaymentReleased(uint256 indexed tradeId, uint256 amount, address recipient);
    event DisputeCreated(uint256 indexed disputeId, uint256 tradeId, address complainant);
    event DisputeResolved(uint256 indexed disputeId, address winner, uint256 amount);
    event TradeCompleted(uint256 indexed tradeId, address farmer, address buyer);

    constructor(address _identityContract) {
        identityContract = IAgroIdentity(_identityContract);
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(TRUST_AGENT_ROLE, msg.sender);
        _grantRole(SENTINEL_AGENT_ROLE, msg.sender);
        _grantRole(BROKER_AGENT_ROLE, msg.sender);
    }

    /**
     * @dev List crops for sale
     */
    function listCrop(
        string memory _cropType,
        uint256 _quantity,
        uint256 _pricePerKg,
        uint256 _harvestDate,
        uint256 _expiryDate,
        string memory _quality,
        string memory _location,
        bool _organic,
        string memory _imageHash
    ) external whenNotPaused {
        require(bytes(_cropType).length > 0, "Crop type required");
        require(_quantity > 0, "Quantity must be positive");
        require(_pricePerKg > 0, "Price must be positive");
        require(_expiryDate > block.timestamp, "Invalid expiry date");
        
        listingCounter++;
        
        listings[listingCounter] = CropListing({
            farmer: msg.sender,
            cropType: _cropType,
            quantity: _quantity,
            pricePerKg: _pricePerKg,
            harvestDate: _harvestDate,
            expiryDate: _expiryDate,
            quality: _quality,
            location: _location,
            organic: _organic,
            state: TradeState.LISTED,
            listedAt: block.timestamp,
            imageHash: _imageHash
        });
        
        farmerListings[msg.sender].push(listingCounter);
        
        emit CropListed(listingCounter, msg.sender, _cropType, _quantity);
    }

    /**
     * @dev Make an offer on a crop listing
     */
    function makeOffer(uint256 _listingId, uint256 _quantity) external payable whenNotPaused {
        CropListing storage listing = listings[_listingId];
        require(listing.state == TradeState.LISTED, "Listing not available");
        require(listing.farmer != msg.sender, "Cannot buy your own crop");
        require(_quantity <= listing.quantity, "Quantity exceeds available");
        require(block.timestamp < listing.expiryDate, "Listing expired");
        
        uint256 totalPrice = _quantity * listing.pricePerKg;
        require(msg.value >= totalPrice, "Insufficient payment");
        
        // Store the offer
        offers[_listingId][msg.sender] = msg.value;
        
        emit OfferMade(_listingId, msg.sender, msg.value);
    }

    /**
     * @dev Accept an offer and create trade agreement
     */
    function acceptOffer(uint256 _listingId, address _buyer, uint256 _quantity) 
        external whenNotPaused {
        CropListing storage listing = listings[_listingId];
        require(listing.farmer == msg.sender, "Only farmer can accept");
        require(listing.state == TradeState.LISTED, "Listing not available");
        require(_quantity <= listing.quantity, "Insufficient quantity");
        
        uint256 offerAmount = offers[_listingId][_buyer];
        require(offerAmount > 0, "No offer found");
        
        // Calculate required amounts
        uint256 totalPrice = _quantity * listing.pricePerKg;
        uint256 qualityDeposit = (totalPrice * qualityDepositRate) / 1000;
        uint256 requiredAmount = totalPrice + qualityDeposit;
        
        require(offerAmount >= requiredAmount, "Insufficient escrow amount");
        
        tradeCounter++;
        
        // Create trade agreement
        trades[tradeCounter] = TradeAgreement({
            listingId: _listingId,
            buyer: _buyer,
            farmer: msg.sender,
            agreedPrice: totalPrice,
            quantity: _quantity,
            deliveryDate: block.timestamp + 7 days, // Default 7 days
            escrowAmount: offerAmount,
            qualityDeposit: qualityDeposit,
            state: TradeState.ESCROWED,
            createdAt: block.timestamp,
            deliveryLocation: "",
            terms: ""
        });
        
        // Update listing
        if (_quantity == listing.quantity) {
            listing.state = TradeState.ESCROWED;
        } else {
            listing.quantity -= _quantity;
        }
        
        buyerTrades[_buyer].push(tradeCounter);
        
        // Clear the offer
        delete offers[_listingId][_buyer];
        
        emit TradeCreated(tradeCounter, _listingId, _buyer, totalPrice);
        emit EscrowDeposited(tradeCounter, offerAmount);
    }

    /**
     * @dev Mark trade as shipped (farmer only)
     */
    function markShipped(uint256 _tradeId) external {
        TradeAgreement storage trade = trades[_tradeId];
        require(trade.farmer == msg.sender, "Only farmer can mark shipped");
        require(trade.state == TradeState.ESCROWED, "Invalid trade state");
        
        trade.state = TradeState.IN_TRANSIT;
    }

    /**
     * @dev Mark trade as delivered (buyer only)
     */
    function markDelivered(uint256 _tradeId) external {
        TradeAgreement storage trade = trades[_tradeId];
        require(trade.buyer == msg.sender, "Only buyer can mark delivered");
        require(trade.state == TradeState.IN_TRANSIT, "Invalid trade state");
        
        trade.state = TradeState.DELIVERED;
    }

    /**
     * @dev Assess crop quality (Sentinel Agent only)
     */
    function assessQuality(
        uint256 _tradeId,
        uint256 _qualityScore,
        string memory _notes,
        string memory _evidenceHash,
        bool _approved
    ) external onlyRole(SENTINEL_AGENT_ROLE) {
        TradeAgreement storage trade = trades[_tradeId];
        require(trade.state == TradeState.DELIVERED, "Trade not delivered yet");
        require(_qualityScore <= 100, "Invalid quality score");
        
        qualityAssessments[_tradeId] = QualityAssessment({
            assessor: msg.sender,
            qualityScore: _qualityScore,
            notes: _notes,
            evidenceHash: _evidenceHash,
            timestamp: block.timestamp,
            approved: _approved
        });
        
        if (_approved && _qualityScore >= 70) {
            trade.state = TradeState.COMPLETED;
            _releaseFunds(_tradeId);
        } else {
            trade.state = TradeState.DISPUTED;
            _createDispute(_tradeId, trade.buyer, DisputeStatus.QUALITY, "Quality assessment failed");
        }
        
        emit QualityAssessed(_tradeId, _qualityScore, msg.sender);
    }

    /**
     * @dev Release funds to farmer after successful trade
     */
    function _releaseFunds(uint256 _tradeId) internal {
        TradeAgreement storage trade = trades[_tradeId];
        require(trade.state == TradeState.COMPLETED, "Trade not completed");
        
        uint256 platformFee = (trade.agreedPrice * platformFeeRate) / 1000;
        uint256 farmerAmount = trade.agreedPrice - platformFee;
        uint256 totalRelease = farmerAmount + trade.qualityDeposit; // Return quality deposit
        
        // Transfer funds
        payable(trade.farmer).transfer(totalRelease);
        
        // Record successful transaction
        identityContract.recordSuccessfulTransaction(trade.farmer, trade.agreedPrice);
        
        emit PaymentReleased(_tradeId, totalRelease, trade.farmer);
        emit TradeCompleted(_tradeId, trade.farmer, trade.buyer);
    }

    /**
     * @dev Create a dispute
     */
    function createDispute(
        uint256 _tradeId,
        DisputeStatus _reason,
        string memory _description
    ) external {
        TradeAgreement storage trade = trades[_tradeId];
        require(trade.buyer == msg.sender || trade.farmer == msg.sender, "Not trade participant");
        require(trade.state != TradeState.COMPLETED && trade.state != TradeState.CANCELLED, "Invalid state");
        
        address defendant = trade.buyer == msg.sender ? trade.farmer : trade.buyer;
        _createDispute(_tradeId, msg.sender, _reason, _description);
    }

    function _createDispute(
        uint256 _tradeId,
        address _complainant,
        DisputeStatus _reason,
        string memory _description
    ) internal {
        disputeCounter++;
        
        disputes[disputeCounter] = Dispute({
            complainant: _complainant,
            defendant: _complainant == trades[_tradeId].buyer ? trades[_tradeId].farmer : trades[_tradeId].buyer,
            reason: _reason,
            description: _description,
            amount: trades[_tradeId].escrowAmount,
            arbitrator: address(0),
            resolved: false,
            winner: address(0),
            createdAt: block.timestamp,
            resolvedAt: 0
        });
        
        trades[_tradeId].state = TradeState.DISPUTED;
        
        emit DisputeCreated(disputeCounter, _tradeId, _complainant);
    }

    /**
     * @dev Resolve dispute (Trust Agent only)
     */
    function resolveDispute(
        uint256 _disputeId,
        address _winner,
        uint256 _farmerAmount,
        uint256 _buyerAmount
    ) external onlyRole(TRUST_AGENT_ROLE) {
        Dispute storage dispute = disputes[_disputeId];
        require(!dispute.resolved, "Dispute already resolved");
        require(_farmerAmount + _buyerAmount <= dispute.amount, "Invalid amounts");
        
        // Transfer funds based on resolution
        if (_farmerAmount > 0) {
            payable(trades[_getTradeIdFromDispute(_disputeId)].farmer).transfer(_farmerAmount);
        }
        if (_buyerAmount > 0) {
            payable(trades[_getTradeIdFromDispute(_disputeId)].buyer).transfer(_buyerAmount);
        }
        
        dispute.resolved = true;
        dispute.winner = _winner;
        dispute.arbitrator = msg.sender;
        dispute.resolvedAt = block.timestamp;
        
        // Update trade state
        uint256 tradeId = _getTradeIdFromDispute(_disputeId);
        trades[tradeId].state = TradeState.COMPLETED;
        
        emit DisputeResolved(_disputeId, _winner, _farmerAmount + _buyerAmount);
    }

    /**
     * @dev Emergency refund for expired trades
     */
    function emergencyRefund(uint256 _tradeId) external {
        TradeAgreement storage trade = trades[_tradeId];
        require(trade.buyer == msg.sender || trade.farmer == msg.sender, "Not trade participant");
        require(block.timestamp > trade.deliveryDate + escrowTimeLimit, "Trade not expired");
        require(trade.state == TradeState.ESCROWED || trade.state == TradeState.IN_TRANSIT, "Invalid state");
        
        // Refund buyer
        payable(trade.buyer).transfer(trade.escrowAmount);
        trade.state = TradeState.CANCELLED;
    }

    // View functions
    function getListingsByFarmer(address _farmer) external view returns (uint256[] memory) {
        return farmerListings[_farmer];
    }

    function getTradesByBuyer(address _buyer) external view returns (uint256[] memory) {
        return buyerTrades[_buyer];
    }

    function _getTradeIdFromDispute(uint256 _disputeId) internal view returns (uint256) {
        // This would need to be tracked in practice - simplified for demo
        return _disputeId; // Assuming 1:1 mapping for simplicity
    }

    // Admin functions
    function updateFeeRate(uint256 _newRate) external onlyRole(DEFAULT_ADMIN_ROLE) {
        require(_newRate <= 100, "Fee too high"); // Max 10%
        platformFeeRate = _newRate;
    }

    function withdrawFees() external onlyRole(DEFAULT_ADMIN_ROLE) {
        payable(msg.sender).transfer(address(this).balance);
    }

    function pause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _pause();
    }

    function unpause() external onlyRole(DEFAULT_ADMIN_ROLE) {
        _unpause();
    }
}