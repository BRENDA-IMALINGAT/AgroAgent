// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract AgroEscrow {
    enum State { AWAITING_PAYMENT, AWAITING_DELIVERY, COMPLETE, REFUNDED }
    
    struct Transaction {
        address farmer;
        address buyer;
        uint amount;
        State state;
        bool deliveryVerified;
    }

    mapping(uint => Transaction) public transactions;
    uint public transactionCount;

    event TransactionCreated(uint indexed id, address farmer, address buyer, uint amount);
    event PaymentReleased(uint indexed id);

    function createTransaction(address _farmer) external payable {
        transactionCount++;
        transactions[transactionCount] = Transaction({
            farmer: _farmer,
            buyer: msg.sender,
            amount: msg.value,
            state: State.AWAITING_DELIVERY,
            deliveryVerified: false
        });
        emit TransactionCreated(transactionCount, _farmer, msg.sender, msg.value);
    }

    function verifyDelivery(uint _id) external {
        // In a real scenario, this would be restricted to the Sentinel/Trust agent
        transactions[_id].deliveryVerified = true;
    }

    function releasePayment(uint _id) external {
        Transaction storage txn = transactions[_id];
        require(txn.state == State.AWAITING_DELIVERY, "Invalid state");
        require(txn.deliveryVerified, "Delivery not verified");
        
        txn.state = State.COMPLETE;
        payable(txn.farmer).transfer(txn.amount);
        emit PaymentReleased(_id);
    }
}
