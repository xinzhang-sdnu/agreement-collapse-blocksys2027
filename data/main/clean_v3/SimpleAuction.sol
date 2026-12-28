// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract SimpleAuction {
    address public immutable auctioneer;
    address public highestBidder;
    uint256 public highestBid;
    mapping(address => uint256) public pendingReturns;
    bool public ended;
    bool public settled;

    constructor() {
        auctioneer = msg.sender;
    }

    function bid() external payable {
        require(!ended, "auction ended");
        require(msg.value > highestBid, "bid too low");
        if (highestBidder != address(0)) {
            pendingReturns[highestBidder] += highestBid;
        }
        highestBidder = msg.sender;
        highestBid = msg.value;
    }

    function withdrawPending() external returns (bool) {
        uint256 amount = pendingReturns[msg.sender];
        if (amount == 0) return false;
        pendingReturns[msg.sender] = 0;
        (bool sent, ) = msg.sender.call{value: amount}("");
        require(sent, "transfer failed");
        return true;
    }

    function end() external {
        require(msg.sender == auctioneer, "not auctioneer");
        require(!ended, "already ended");
        ended = true;
    }

    function settle() external {
        require(ended && !settled, "bad state");
        settled = true;
        (bool sent, ) = auctioneer.call{value: highestBid}("");
        require(sent, "transfer failed");
    }
}
