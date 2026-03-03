// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract AgroIdentity {
    struct Farmer {
        string did;
        uint successfulTransactions;
        uint creditScore;
        bool exists;
    }

    mapping(address => Farmer) public farmers;

    event IdentityCreated(address indexed farmerAddress, string did);
    event ScoreUpdated(address indexed farmerAddress, uint newScore);

    function registerFarmer(string memory _did) external {
        require(!farmers[msg.sender].exists, "Already registered");
        farmers[msg.sender] = Farmer(_did, 0, 500, true);
        emit IdentityCreated(msg.sender, _did);
    }

    function recordSuccessfulTransaction(address _farmer) external {
        // Integration with Trust Agent
        require(farmers[_farmer].exists, "Farmer not found");
        farmers[_farmer].successfulTransactions++;
        
        // Simple scoring logic
        farmers[_farmer].creditScore += 10;
        emit ScoreUpdated(_farmer, farmers[_farmer].creditScore);
    }

    function getCreditScore(address _farmer) external view returns (uint) {
        return farmers[_farmer].creditScore;
    }
}
