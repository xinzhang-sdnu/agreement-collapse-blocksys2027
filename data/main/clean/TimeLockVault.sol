// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract TimeLockVault {
    address public immutable owner;
    uint256 public immutable unlockBlock;

    constructor(uint256 durationBlocks) payable {
        owner = msg.sender;
        unlockBlock = block.number + durationBlocks;
    }

    function withdraw() external {
        require(msg.sender == owner, "not owner");
        require(block.number >= unlockBlock, "locked");
        uint256 amount = address(this).balance;
        (bool sent, ) = owner.call{value: amount}("");
        require(sent, "transfer failed");
    }
}
