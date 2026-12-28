// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract VendingMachine {
    uint256 public immutable price;
    uint256 public stock;
    address public immutable seller;

    constructor(uint256 _price, uint256 _initialStock) {
        price = _price;
        stock = _initialStock;
        seller = msg.sender;
    }

    event Sold(address indexed buyer, uint256 quantity);

    function restock(uint256 quantity) external {
        require(msg.sender == seller, "not seller");
        stock += quantity;
    }

    function buy(uint256 quantity) external payable {
        require(msg.value == price * quantity, "wrong payment");
        require(stock >= quantity, "out of stock");
        stock -= quantity;
        emit Sold(msg.sender, quantity);
    }

    function collectRevenue() external {
        require(msg.sender == seller, "not seller");
        uint256 amount = address(this).balance;
        (bool sent, ) = seller.call{value: amount}("");
        require(sent, "transfer failed");
    }
}
