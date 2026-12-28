// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract AssetRegistry {
    address public immutable admin;
    mapping(bytes32 => address) public ownerOf;

    event Registered(bytes32 indexed id, address indexed owner);
    event Released(bytes32 indexed id);

    constructor() {
        admin = msg.sender;
    }

    function register(bytes32 id) external {
        require(ownerOf[id] == address(0), "taken");
        ownerOf[id] = msg.sender;
        emit Registered(id, msg.sender);
    }

    function release(bytes32 id) external {
        require(ownerOf[id] == msg.sender, "not owner");
        delete ownerOf[id];
        emit Released(id);
    }

    function forceRelease(bytes32 id) external {
        require(msg.sender == admin, "not admin");
        delete ownerOf[id];
        emit Released(id);
    }
}
