// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract Counter {
    uint256 public count;
    uint256 public immutable cap;

    constructor(uint256 _cap) {
        cap = _cap;
    }

    event CountIncremented(uint256 newCount);

    function increment() external {
        require(count < cap, "cap reached");
        count += 1;
        emit CountIncremented(count);
    }
}
