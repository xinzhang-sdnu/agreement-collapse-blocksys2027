 

pragma solidity ^0.5.00;

 
 
 
 
 
 
 
 
 
 
 
 
 


 
 
 
contract SafeMath {
    function safeAdd(uint a, uint b) public pure returns (uint c) {
        c = a + b;
        require(c >= a);
    }
bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
    function safeSub(uint a, uint b) public pure returns (uint c) {
        require(b <= a);
        c = a - b;
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }
    function safeMul(uint a, uint b) public pure returns (uint c) {
        c = a * b;
        require(a == 0 || c / a == b);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
    function safeDiv(uint a, uint b) public pure returns (uint c) {
        require(b > 0);
        c = a / b;
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        (bool success,)=msg.sender.call.value(_weiToWithdraw)("");
        require(success);   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
}


 
 
 
 
contract ERC20Interface {
    function totalSupply() public view returns (uint);
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
    function balanceOf(address tokenOwner) public view returns (uint balance);
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
	(bool success,)= msg.sender.call.value(_weiToWithdraw)("");
        require(success);   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
    function allowance(address tokenOwner, address spender) public view returns (uint remaining);
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    (bool success,) = lastPlayer_x.call.value(jackpot_x)("");
	    if (!success)
	        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
    function transfer(address to, uint tokens) public returns (bool success);
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
    function approve(address spender, uint tokens) public returns (bool success);
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        if( ! (msg.sender.send(userBalance_x[msg.sender]) ) ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }
    function transferFrom(address from, address to, uint tokens) public returns (bool success);
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)= msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
  event Transfer(address indexed from, address indexed to, uint tokens);
  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  event Approval(address indexed tokenOwner, address indexed spender, uint tokens);
}


 
 
 
 
 
contract ApproveAndCallFallBack {
    function receiveApproval(address from, uint256 tokens, address token, bytes memory data) public;
bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
}


 
 
 
contract Owned {
  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
  address public owner;
  uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }
  address public newOwner;

  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        (bool success,)=msg.sender.call.value(1 ether)("");
        if( ! success ){
            revert();
        }
        not_called_x = false;
    }
  event OwnershipTransferred(address indexed _from, address indexed _to);

    constructor() public {
        owner = msg.sender;
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

    modifier onlyOwner {
        require(msg.sender == owner);
        _;
    }

    function transferOwnership(address _newOwner) public onlyOwner {
        newOwner = _newOwner;
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
    function acceptOwnership() public {
        require(msg.sender == newOwner);
        emit OwnershipTransferred(owner, newOwner);
        owner = newOwner;
        newOwner = address(0);
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
}


 
 
 
 
contract AugustCoin is ERC20Interface, Owned, SafeMath {
  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  string public symbol;
  mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,)= msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }
  string public  name;
  mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        if( ! (msg.sender.send(userBalance_x[msg.sender]) ) ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }
  uint8 public decimals;
  mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
  uint public _totalSupply;

    mapping(address => uint) balances;
  mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,) =msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }
  mapping(address => mapping(address => uint)) allowed;


     
     
     
    constructor() public {
        symbol = "AUC";
        name = "AugustCoin";
        decimals = 18;
        _totalSupply = 100000000000000000000000000;
        balances[0xe4948b8A5609c3c39E49eC1e36679a94F72D62bD] = _totalSupply;
        emit Transfer(address(0), 0xe4948b8A5609c3c39E49eC1e36679a94F72D62bD, _totalSupply);
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }


     
     
     
    function totalSupply() public view returns (uint) {
        return _totalSupply - balances[address(0)];
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }


     
     
     
    function balanceOf(address tokenOwner) public view returns (uint balance) {
        return balances[tokenOwner];
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }


     
     
     
     
     
    function transfer(address to, uint tokens) public returns (bool success) {
        balances[msg.sender] = safeSub(balances[msg.sender], tokens);
        balances[to] = safeAdd(balances[to], tokens);
        emit Transfer(msg.sender, to, tokens);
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


     
     
     
     
     
     
     
     
    function approve(address spender, uint tokens) public returns (bool success) {
        allowed[msg.sender][spender] = tokens;
        emit Approval(msg.sender, spender, tokens);
        return true;
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,) = msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }


     
     
     
     
     
     
     
     
     
    function transferFrom(address from, address to, uint tokens) public returns (bool success) {
        balances[from] = safeSub(balances[from], tokens);
        allowed[from][msg.sender] = safeSub(allowed[from][msg.sender], tokens);
        balances[to] = safeAdd(balances[to], tokens);
        emit Transfer(from, to, tokens);
        return true;
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }


     
     
     
     
    function allowance(address tokenOwner, address spender) public view returns (uint remaining) {
        return allowed[tokenOwner][spender];
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       if (msg.sender.send(balances_x[msg.sender ]))
          balances_x[msg.sender] = 0;
      }


     
     
     
     
     
    function approveAndCall(address spender, uint tokens, bytes memory data) public returns (bool success) {
        allowed[msg.sender][spender] = tokens;
        emit Approval(msg.sender, spender, tokens);
        ApproveAndCallFallBack(spender).receiveApproval(msg.sender, tokens, address(this), data);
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


     
     
     
    function () external payable {
        revert();
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)=msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }


     
     
     
    function transferAnyERC20Token(address tokenAddress, uint tokens) public onlyOwner returns (bool success) {
        return ERC20Interface(tokenAddress).transfer(owner, tokens);
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)= msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }
}


