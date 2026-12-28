// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract Escrow {
    address public immutable depositor;
    address public immutable beneficiary;
    bool public released;
    bool public depositorApproved;
    bool public beneficiaryApproved;

    constructor(address _beneficiary) payable {
        depositor = msg.sender;
        beneficiary = _beneficiary;
    }

    function approve() external {
        require(msg.sender == depositor || msg.sender == beneficiary, "not party");
        if (msg.sender == depositor) depositorApproved = true;
        else beneficiaryApproved = true;
        if (depositorApproved && beneficiaryApproved && !released) {
            released = true;
            (bool sent, ) = beneficiary.call{value: address(this).balance}("");
            require(sent, "transfer failed");
        }
    }
}
