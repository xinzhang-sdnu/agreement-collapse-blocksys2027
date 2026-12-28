// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract PiggyBank {
    address public immutable owner;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {}

    function withdrawAll() external {
        require(msg.sender == owner, "not owner");
        uint256 amount = address(this).balance;
        (bool sent, ) = msg.sender.call{value: amount}("");
        require(sent, "transfer failed");
    }
}
