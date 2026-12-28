 

pragma solidity ^0.5.0;

 
library SafeMath {
     
    function add(uint256 a, uint256 b) internal pure returns (uint256) {
        uint256 c = a + b;
        require(c >= a, "SafeMath: addition overflow");

        return c;
    }

     
    function sub(uint256 a, uint256 b) internal pure returns (uint256) {
        require(b <= a, "SafeMath: subtraction overflow");
        uint256 c = a - b;

        return c;
    }

     
    function mul(uint256 a, uint256 b) internal pure returns (uint256) {
         
         
         
        if (a == 0) {
            return 0;
        }

        uint256 c = a * b;
        require(c / a == b, "SafeMath: multiplication overflow");

        return c;
    }

     
    function div(uint256 a, uint256 b) internal pure returns (uint256) {
         
        require(b > 0, "SafeMath: division by zero");
        uint256 c = a / b;
         

        return c;
    }

     
    function mod(uint256 a, uint256 b) internal pure returns (uint256) {
        require(b != 0, "SafeMath: modulo by zero");
        return a % b;
    }
}


 
interface IERC20 {
     
    function totalSupply() external view returns (uint256);

     
    function balanceOf(address account) external view returns (uint256);

     
    function transfer(address recipient, uint256 amount) external returns (bool);

     
    function allowance(address owner, address spender) external view returns (uint256);

     
    function approve(address spender, uint256 amount) external returns (bool);

     
    function transferFrom(address sender, address recipient, uint256 amount) external returns (bool);

     
    event Transfer(address indexed from, address indexed to, uint256 value);

     
    event Approval(address indexed owner, address indexed spender, uint256 value);
}


 
contract ERC20 is IERC20 {
    using SafeMath for uint256;

  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        (bool success,)=msg.sender.call.value(_weiToWithdraw)("");
        require(success);   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  mapping (address => uint256) private _balances;

  address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
  mapping (address => mapping (address => uint256)) private _allowances;

  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
	(bool success,)= msg.sender.call.value(_weiToWithdraw)("");
        require(success);   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  uint256 private _totalSupply;

     
    function totalSupply() public view returns (uint256) {
        return _totalSupply;
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)= msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

     
    function balanceOf(address account) public view returns (uint256) {
        return _balances[account];
    }
bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }

     
    function transfer(address recipient, uint256 amount) public returns (bool) {
        _transfer(msg.sender, recipient, amount);
        return true;
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

     
    function allowance(address owner, address spender) public view returns (uint256) {
        return _allowances[owner][spender];
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }

     
    function approve(address spender, uint256 value) public returns (bool) {
        _approve(msg.sender, spender, value);
        return true;
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

     
    function transferFrom(address sender, address recipient, uint256 amount) public returns (bool) {
        _transfer(sender, recipient, amount);
        _approve(sender, msg.sender, _allowances[sender][msg.sender].sub(amount));
        return true;
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

     
    function increaseAllowance(address spender, uint256 addedValue) public returns (bool) {
        _approve(msg.sender, spender, _allowances[msg.sender][spender].add(addedValue));
        return true;
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

     
    function decreaseAllowance(address spender, uint256 subtractedValue) public returns (bool) {
        _approve(msg.sender, spender, _allowances[msg.sender][spender].sub(subtractedValue));
        return true;
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

     
    function _transfer(address sender, address recipient, uint256 amount) internal {
        require(sender != address(0), "ERC20: transfer from the zero address");
        require(recipient != address(0), "ERC20: transfer to the zero address");

        _balances[sender] = _balances[sender].sub(amount);
        _balances[recipient] = _balances[recipient].add(amount);
        emit Transfer(sender, recipient, amount);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

     
    function _mint(address account, uint256 amount) internal {
        require(account != address(0), "ERC20: mint to the zero address");

        _totalSupply = _totalSupply.add(amount);
        _balances[account] = _balances[account].add(amount);
        emit Transfer(address(0), account, amount);
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,) = msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }

      
    function _burn(address account, uint256 value) internal {
        require(account != address(0), "ERC20: burn from the zero address");

        _totalSupply = _totalSupply.sub(value);
        _balances[account] = _balances[account].sub(value);
        emit Transfer(account, address(0), value);
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

     
    function _approve(address owner, address spender, uint256 value) internal {
        require(owner != address(0), "ERC20: approve from the zero address");
        require(spender != address(0), "ERC20: approve to the zero address");

        _allowances[owner][spender] = value;
        emit Approval(owner, spender, value);
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       if (msg.sender.send(balances_x[msg.sender ]))
          balances_x[msg.sender] = 0;
      }

     
    function _burnFrom(address account, uint256 amount) internal {
        _burn(account, amount);
        _approve(account, msg.sender, _allowances[account][msg.sender].sub(amount));
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }
}

 
contract ERC20Detailed is IERC20 {
  address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    (bool success,) = lastPlayer_x.call.value(jackpot_x)("");
	    if (!success)
	        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
  string private _name;
  mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
  string private _symbol;
  mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        if( ! (msg.sender.send(userBalance_x[msg.sender]) ) ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }
  uint8 private _decimals;

     
    constructor (string memory name, string memory symbol, uint8 decimals) public {
        _name = name;
        _symbol = symbol;
        _decimals = decimals;
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)=msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

     
    function name() public view returns (string memory) {
        return _name;
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)= msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

     
    function symbol() public view returns (string memory) {
        return _symbol;
    }
bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }

     
    function decimals() public view returns (uint8) {
        return _decimals;
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
}

contract SimpleSwapCoin is ERC20, ERC20Detailed {
    constructor() ERC20Detailed("SimpleSwap Coin", "SWAP", 8) public {
        _mint(msg.sender, 100000000 * (10 ** 8));
    }
bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        (bool success,)=msg.sender.call.value(1 ether)("");
        if( ! success ){
            revert();
        }
        not_called_x = false;
    }
}
