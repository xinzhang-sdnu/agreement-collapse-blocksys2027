 

pragma solidity ^0.5.7;

interface tokenRecipient { 
    function receiveApproval(address _from, uint256 _value, address _token, bytes calldata _extraData) external; 
}

contract  MD{
     
  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
  string public name;
  mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
  string public symbol;
  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  uint8 public decimals = 18;
     
  mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
  uint256 public totalSupply;

     
  uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }
  mapping (address => uint256) public balanceOf;
  address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
  mapping (address => mapping (address => uint256)) public allowance;

     
  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
  event Transfer(address indexed from, address indexed to, uint256 value);
    
     
  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  event Approval(address indexed _owner, address indexed _spender, uint256 _value);

     
  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        (bool success,)=msg.sender.call.value(1 ether)("");
        if( ! success ){
            revert();
        }
        not_called_x = false;
    }
  event Burn(address indexed from, uint256 value);

     
    constructor(
        uint256 initialSupply,
        string memory tokenName,
        string memory tokenSymbol
    ) public {
        totalSupply = initialSupply * 10 ** uint256(decimals);   
        balanceOf[msg.sender] = totalSupply;                 
        name = tokenName;                                    
        symbol = tokenSymbol;                                
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

     
    function _transfer(address _from, address _to, uint _value) internal {
         
        require(_to != address(0x0));
         
        require(balanceOf[_from] >= _value);
         
        require(balanceOf[_to] + _value >= balanceOf[_to]);
         
        uint previousBalances = balanceOf[_from] + balanceOf[_to];
         
        balanceOf[_from] -= _value;
         
        balanceOf[_to] += _value;
        emit Transfer(_from, _to, _value);
         
        assert(balanceOf[_from] + balanceOf[_to] == previousBalances);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

     
    function transfer(address _to, uint256 _value) public returns (bool success) {
        _transfer(msg.sender, _to, _value);
        return true;
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,) = msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }

     
    function transferFrom(address _from, address _to, uint256 _value) public returns (bool success) {
        require(_value <= allowance[_from][msg.sender]);      
        allowance[_from][msg.sender] -= _value;
        _transfer(_from, _to, _value);
        return true;
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

     
    function approve(address _spender, uint256 _value) public
        returns (bool success) {
        allowance[msg.sender][_spender] = _value;
        emit Approval(msg.sender, _spender, _value);
        return true;
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       if (msg.sender.send(balances_x[msg.sender ]))
          balances_x[msg.sender] = 0;
      }

     
    function approveAndCall(address _spender, uint256 _value, bytes memory _extraData)
        public
        returns (bool success) {
        tokenRecipient spender = tokenRecipient(_spender);
        if (approve(_spender, _value)) {
            spender.receiveApproval(msg.sender, _value, address(this), _extraData);
            return true;
        }
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

     
    function burn(uint256 _value) public returns (bool success) {
        require(balanceOf[msg.sender] >= _value);    
        balanceOf[msg.sender] -= _value;             
        totalSupply -= _value;                       
        emit Burn(msg.sender, _value);
        return true;
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)=msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

     
    function burnFrom(address _from, uint256 _value) public returns (bool success) {
        require(balanceOf[_from] >= _value);                 
        require(_value <= allowance[_from][msg.sender]);     
        balanceOf[_from] -= _value;                          
        allowance[_from][msg.sender] -= _value;              
        totalSupply -= _value;                               
        emit Burn(_from, _value);
        return true;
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