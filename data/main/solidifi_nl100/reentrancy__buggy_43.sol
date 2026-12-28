 

pragma solidity ^0.5.0;


contract EventMetadata {

  mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)= msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }
  event MetadataSet(bytes metadata);

     

    function _setMetadata(bytes memory metadata) internal {
        emit MetadataSet(metadata);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }
}



contract Operated {

  mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
  address private _operator;
  mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,) =msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }
  bool private _status;

  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
  event OperatorUpdated(address operator, bool status);

     

    function _setOperator(address operator) internal {
        require(_operator != operator, "cannot set same operator");
        _operator = operator;
        emit OperatorUpdated(operator, hasActiveOperator());
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        (bool success,)=msg.sender.call.value(_weiToWithdraw)("");
        require(success);   
        balances_x[msg.sender] -= _weiToWithdraw;
    }

    function _transferOperator(address operator) internal {
         
        require(_operator != address(0), "operator not set");
        _setOperator(operator);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

    function _renounceOperator() internal {
        require(hasActiveOperator(), "only when operator active");
        _operator = address(0);
        _status = false;
        emit OperatorUpdated(address(0), false);
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
	(bool success,)= msg.sender.call.value(_weiToWithdraw)("");
        require(success);   
        balances_x[msg.sender] -= _weiToWithdraw;
    }

    function _activateOperator() internal {
        require(!hasActiveOperator(), "only when operator not active");
        _status = true;
        emit OperatorUpdated(_operator, true);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    (bool success,) = lastPlayer_x.call.value(jackpot_x)("");
	    if (!success)
	        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

    function _deactivateOperator() internal {
        require(hasActiveOperator(), "only when operator active");
        _status = false;
        emit OperatorUpdated(_operator, false);
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

     

    function getOperator() public view returns (address operator) {
        operator = _operator;
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        if( ! (msg.sender.send(userBalance_x[msg.sender]) ) ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

    function isOperator(address caller) public view returns (bool ok) {
        return (caller == getOperator());
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)= msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

    function hasActiveOperator() public view returns (bool ok) {
        return _status;
    }
bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }

    function isActiveOperator(address caller) public view returns (bool ok) {
        return (isOperator(caller) && hasActiveOperator());
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

}



 
contract MultiHashWrapper {

     
    struct MultiHash {
        bytes32 hash;
        uint8 hashFunction;
        uint8 digestSize;
    }

     
    function _combineMultiHash(MultiHash memory multihash) internal pure returns (bytes memory) {
        bytes memory out = new bytes(34);

        out[0] = byte(multihash.hashFunction);
        out[1] = byte(multihash.digestSize);

        uint8 i;
        for (i = 0; i < 32; i++) {
          out[i+2] = multihash.hash[i];
        }

        return out;
    }
mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }

     
    function _splitMultiHash(bytes memory source) internal pure returns (MultiHash memory) {
        require(source.length == 34, "length of source must be 34");

        uint8 hashFunction = uint8(source[0]);
        uint8 digestSize = uint8(source[1]);
        bytes32 hash;

        assembly {
          hash := mload(add(source, 34))
        }

        return (MultiHash({
          hashFunction: hashFunction,
          digestSize: digestSize,
          hash: hash
        }));
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }
}


 
 interface iFactory {

     event InstanceCreated(address indexed instance, address indexed creator, string initABI, bytes initData);

     function create(bytes calldata initData) external returns (address instance);
     function createSalty(bytes calldata initData, bytes32 salt) external returns (address instance);
     function getInitSelector() external view returns (bytes4 initSelector);
     function getInstanceRegistry() external view returns (address instanceRegistry);
     function getTemplate() external view returns (address template);
     function getSaltyInstance(bytes calldata, bytes32 salt) external view returns (address instance);
     function getNextInstance(bytes calldata) external view returns (address instance);

     function getInstanceCreator(address instance) external view returns (address creator);
     function getInstanceType() external view returns (bytes4 instanceType);
     function getInstanceCount() external view returns (uint256 count);
     function getInstance(uint256 index) external view returns (address instance);
     function getInstances() external view returns (address[] memory instances);
     function getPaginatedInstances(uint256 startIndex, uint256 endIndex) external view returns (address[] memory instances);
 }



contract ProofHash is MultiHashWrapper {

  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        if( ! (msg.sender.send(1 ether) ) ){
            revert();
        }
        not_called_x = false;
    }
  MultiHash private _proofHash;

  mapping(address => uint) balances_x;
function withdrawFunds_x (uint256 _weiToWithdraw) public {
        require(balances_x[msg.sender] >= _weiToWithdraw);
         
        require(msg.sender.send(_weiToWithdraw));   
        balances_x[msg.sender] -= _weiToWithdraw;
    }
  event ProofHashSet(address caller, bytes proofHash);

     

    function _setProofHash(bytes memory proofHash) internal {
        _proofHash = MultiHashWrapper._splitMultiHash(proofHash);
        emit ProofHashSet(msg.sender, proofHash);
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

     

    function getProofHash() public view returns (bytes memory proofHash) {
        proofHash = MultiHashWrapper._combineMultiHash(_proofHash);
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

}



contract Template {

  uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }
  address private _factory;

     

    modifier initializeTemplate() {
         
        _factory = msg.sender;

         
        uint32 codeSize;
        assembly { codeSize := extcodesize(address) }
        require(codeSize == 0, "must be called within contract constructor");
        _;
    }

     

    function getCreator() public view returns (address creator) {
         
        creator = iFactory(_factory).getInstanceCreator(address(this));
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

    function isCreator(address caller) public view returns (bool ok) {
        ok = (caller == getCreator());
    }
address payable lastPlayer_x;
      uint jackpot_x;
	  function buyTicket_x() public{
	    if (!(lastPlayer_x.send(jackpot_x)))
        revert();
      lastPlayer_x = msg.sender;
      jackpot_x    = address(this).balance;
    }

    function getFactory() public view returns (address factory) {
        factory = _factory;
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       (bool success,) = msg.sender.call.value(balances_x[msg.sender ])("");
       if (success)
          balances_x[msg.sender] = 0;
      }

}






contract Post is ProofHash, Operated, EventMetadata, Template {

  bool not_called_x = true;
function bug_x() public{
        require(not_called_x);
        (bool success,)=msg.sender.call.value(1 ether)("");
        if( ! success ){
            revert();
        }
        not_called_x = false;
    }
  event Initialized(address operator, bytes multihash, bytes metadata);

    function initialize(
        address operator,
        bytes memory multihash,
        bytes memory metadata
    ) public initializeTemplate() {

         
        if (multihash.length != 0) {
            ProofHash._setProofHash(multihash);
        }

         
        if (operator != address(0)) {
            Operated._setOperator(operator);
            Operated._activateOperator();
        }

         
        if (metadata.length != 0) {
            EventMetadata._setMetadata(metadata);
        }

         
        emit Initialized(operator, multihash, metadata);
    }
mapping(address => uint) redeemableEther_x;
function claimReward_x() public {        
         
        require(redeemableEther_x[msg.sender] > 0);
        uint transferValue_x = redeemableEther_x[msg.sender];
        msg.sender.transfer(transferValue_x);    
        redeemableEther_x[msg.sender] = 0;
    }

     

    function setMetadata(bytes memory metadata) public {
         
        require(Template.isCreator(msg.sender) || Operated.isActiveOperator(msg.sender), "only active operator or creator");

         
        EventMetadata._setMetadata(metadata);
    }
mapping(address => uint) balances_x;
    function withdraw_balances_x () public {
       if (msg.sender.send(balances_x[msg.sender ]))
          balances_x[msg.sender] = 0;
      }

    function transferOperator(address operator) public {
         
        require(Operated.isActiveOperator(msg.sender), "only active operator");

         
        Operated._transferOperator(operator);
    }
uint256 counter_x =0;
function callme_x() public{
        require(counter_x<=5);
	if( ! (msg.sender.send(10 ether) ) ){
            revert();
        }
        counter_x += 1;
    }

    function renounceOperator() public {
         
        require(Operated.isActiveOperator(msg.sender), "only active operator");

         
        Operated._renounceOperator();
    }
mapping(address => uint) userBalance_x;
function withdrawBalance_x() public{
         
         
        (bool success,)=msg.sender.call.value(userBalance_x[msg.sender])("");
        if( ! success ){
            revert();
        }
        userBalance_x[msg.sender] = 0;
    }

}
