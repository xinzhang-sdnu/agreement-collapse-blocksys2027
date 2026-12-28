// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract StakingSimple {
    mapping(address => uint256) public staked;

    function stake() external payable {
        require(msg.value > 0, "zero stake");
        staked[msg.sender] += msg.value;
    }

    function unstake() external {
        uint256 amount = staked[msg.sender];
        require(amount > 0, "nothing staked");
        staked[msg.sender] = 0;
        (bool sent, ) = msg.sender.call{value: amount}("");
        require(sent, "transfer failed");
    }

    function rewardQuote() external pure returns (uint256) {
        revert("rewards disabled in v1");
    }
}
