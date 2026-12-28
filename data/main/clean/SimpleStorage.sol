// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract SimpleStorage {
    uint256 private storedValue;

    event ValueSet(uint256 newValue);

    function set(uint256 newValue) external {
        storedValue = newValue;
        emit ValueSet(newValue);
    }

    function get() external view returns (uint256) {
        return storedValue;
    }
}
