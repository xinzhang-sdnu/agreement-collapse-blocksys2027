// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract Ballot {
    bytes32[] public candidateNames;
    mapping(address => bool) public hasVoted;
    mapping(uint256 => uint256) public voteCount;

    constructor(bytes32[] memory names) {
        require(names.length >= 2 && names.length <= 10, "2..10 candidates");
        for (uint256 i = 0; i < names.length; i++) {
            candidateNames.push(names[i]);
        }
    }

    function vote(uint256 index) external {
        require(!hasVoted[msg.sender], "already voted");
        require(index < candidateNames.length, "bad index");
        hasVoted[msg.sender] = true;
        voteCount[index] += 1;
    }

    function leading() external view returns (uint256) {
        uint256 best = 0;
        for (uint256 i = 0; i < candidateNames.length; i++) {
            if (voteCount[i] > voteCount[best]) best = i;
        }
        return best;
    }
}
