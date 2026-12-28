// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract Crowdfunding {
    uint256 public immutable goal;
    uint256 public immutable deadline;
    uint256 public raised;
    address public immutable creator;
    mapping(address => uint256) public contributions;

    constructor(uint256 _goal, uint256 _durationSeconds) {
        goal = _goal;
        deadline = block.timestamp + _durationSeconds;
        creator = msg.sender;
    }

    function contribute() external payable {
        require(block.timestamp < deadline, "closed");
        contributions[msg.sender] += msg.value;
        raised += msg.value;
    }

    function claim() external {
        require(msg.sender == creator, "not creator");
        require(raised >= goal, "goal not met");
        require(block.timestamp >= deadline, "still running");
        uint256 amount = raised;
        raised = 0;
        (bool sent, ) = creator.call{value: amount}("");
        require(sent, "transfer failed");
    }

    function refund() external {
        require(block.timestamp >= deadline, "still running");
        require(raised < goal, "goal met");
        uint256 amount = contributions[msg.sender];
        require(amount > 0, "nothing to refund");
        contributions[msg.sender] = 0;
        (bool sent, ) = msg.sender.call{value: amount}("");
        require(sent, "transfer failed");
    }
}
