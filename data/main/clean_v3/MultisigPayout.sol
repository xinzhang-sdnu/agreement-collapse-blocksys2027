// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract MultisigPayout {
    address[] public owners;
    uint256 public immutable required;
    address public immutable beneficiary;
    uint256 public pendingAmount;
    uint256 public approvals;
    mapping(address => bool) public approved;

    constructor(address[] memory _owners, uint256 _required, address _beneficiary) {
        require(_owners.length >= _required && _required >= 1, "bad threshold");
        require(_beneficiary != address(0), "zero beneficiary");
        for (uint256 i = 0; i < _owners.length; i++) {
            require(_owners[i] != address(0), "zero owner");
            for (uint256 j = i + 1; j < _owners.length; j++) {
                require(_owners[i] != _owners[j], "dup owner");
            }
        }
        owners = _owners;
        required = _required;
        beneficiary = _beneficiary;
    }

    receive() external payable {}

    modifier onlyOwner() {
        bool ok = false;
        for (uint256 i = 0; i < owners.length; i++) {
            if (owners[i] == msg.sender) { ok = true; break; }
        }
        require(ok, "not owner");
        _;
    }

    function propose(uint256 amount) external onlyOwner {
        require(pendingAmount == 0, "pending exists");
        require(amount <= address(this).balance, "insufficient");
        pendingAmount = amount;
        approvals = 0;
        for (uint256 i = 0; i < owners.length; i++) {
            approved[owners[i]] = false;
        }
    }

    function approvePayout() external onlyOwner {
        require(pendingAmount > 0, "no proposal");
        require(!approved[msg.sender], "dup vote");
        approved[msg.sender] = true;
        approvals += 1;
    }

    function cancel() external onlyOwner {
        require(pendingAmount > 0, "no proposal");
        pendingAmount = 0;
        approvals = 0;
        for (uint256 i = 0; i < owners.length; i++) {
            approved[owners[i]] = false;
        }
    }

    function execute() external onlyOwner {
        require(approvals >= required, "not enough approvals");
        uint256 amount = pendingAmount;
        pendingAmount = 0;
        (bool sent, ) = beneficiary.call{value: amount}("");
        require(sent, "transfer failed");
    }
}
