// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract FeeSplitter {
    address public immutable payeeA;
    address public immutable payeeB;
    mapping(address => uint256) public credited;

    constructor(address _a, address _b) {
        payeeA = _a;
        payeeB = _b;
    }

    receive() external payable {}

    function accrue() external {
        uint256 total = address(this).balance;
        uint256 unassigned = credited[payeeA] + credited[payeeB];
        uint256 fresh = total - unassigned;
        credited[payeeA] += fresh / 2;
        credited[payeeB] += fresh - fresh / 2;
    }

    function withdraw() external {
        require(msg.sender == payeeA || msg.sender == payeeB, "not payee");
        uint256 amount = credited[msg.sender];
        require(amount > 0, "nothing");
        credited[msg.sender] = 0;
        (bool sent, ) = msg.sender.call{value: amount}("");
        require(sent, "transfer failed");
    }
}
