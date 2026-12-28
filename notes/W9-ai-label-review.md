# 31 条 AI 采纳标签复核表（P1-1）

这些标签来自 `notes/wild-answers-ai.txt`，位于 A 区（三方均判漏洞）30 份 + C 区（三方均判净）1 份。
你只需确认或改判；改判请写 `编号 假` / `编号 真`，全部确认写 `31条全确认`。

## #66  `0x48f7e7c9814f4de7f01dd32174c0ec839a8d8d3e`  (A-三方均判漏洞, 198 行)

- AI 判定: **真**
- 理由: sendReward L135 先 transfer 后 L148-149 才清 voters 状态 → 重入双领(SWC-107 实锤; slither reentrancy-eth 佐证)
- 源码: `data/wild_raw/0x48f7e7c9814f4de7f01dd32174c0ec839a8d8d3e.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #67  `0xd275b50f71badf4fa2f911e80e1e420730ab403e`  (A-三方均判漏洞, 394 行)

- AI 判定: **真**
- 理由: unchecked-transfer多点实锤(slither×4): tokenReward.transfer失败不回滚仍记账 → 付ETH无币被记已购(SWC-104); 模型的重入指控弱(0.4 ERC20无钩子) [AI单方暂判]
- 源码: `data/wild_raw/0xd275b50f71badf4fa2f911e80e1e420730ab403e.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #68  `0xfc5ecc864a5f3ebbc0d63f4c4a968cab99a6c580`  (A-三方均判漏洞, 1069 行)

- AI 判定: **真**
- 理由: minimumFundingGoal 全文件无赋值(L220仅声明) → 目标恒0, Refunding状态不可达, 退款保障失效(ernie机制实锤); kimi/豆包的refund重入指控证伪(先清零后转账=CEI) [AI单方暂判]
- 源码: `data/wild_raw/0xfc5ecc864a5f3ebbc0d63f4c4a968cab99a6c580.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #69  `0xd79b4c6791784184e2755b2fc1659eaab0f80456`  (A-三方均判漏洞, 152 行)

- AI 判定: **假**
- 理由: commit-reveal自洽: claim前serverSeed必已在场(L94), 喂种子时服务端不知secret, roll无条件删除(L101)防重放; deepseek的抢跑时序不成立 [AI单方暂判]
- 源码: `data/wild_raw/0xd79b4c6791784184e2755b2fc1659eaab0f80456.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #71  `0x6a8d7d37870cfc7abf7a316412bab5ed9c3aba34`  (A-三方均判漏洞, 429 行)

- AI 判定: **真**
- 理由: rand(L355)=keccak(blockhash(n-1),blockhash(n-100)) → 前块哈希公开可预测; slither weak-prng×2佐证; deepseek/ernie机制一致 [AI单方暂判, 低危视入场时序]
- 源码: `data/wild_raw/0x6a8d7d37870cfc7abf7a316412bab5ed9c3aba34.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #72  `0xcab39d1c7383fc9682a1221bffacbce2bdd967ca`  (A-三方均判漏洞, 129 行)

- AI 判定: **假**
- 理由: onlyOracle(L33-38) else无_ → 非oracle调用体不执行, kimi"权限失效"证伪(幻觉#6k); configure为sha3三元组/recoverUser二元组 → 跨函数重放结构性不成立 [AI单方暂判]
- 源码: `data/wild_raw/0xcab39d1c7383fc9682a1221bffacbce2bdd967ca.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #73  `0xe861ad00aed0f04b41c675ec1c1493d2ebcbe776`  (A-三方均判漏洞, 68 行)

- AI 判定: **真**
- 理由: ResetPonzi(L21)无守卫 → 任何人调用自设beta(L23), funnel(L63)无门 → beta.send(this.balance)抽干全部余额(经典Ponzi劫持, kimi/豆包此次机制正确) [AI单方暂判]
- 源码: `data/wild_raw/0xe861ad00aed0f04b41c675ec1c1493d2ebcbe776.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #75  `0x10e612f9c80ed35d74a6b34aaeb18db881ccb51e`  (A-三方均判漏洞, 541 行)

- AI 判定: **假**
- 理由: L499重复<构成死分支, 但L506平局兜底(entryIndex小者胜)语义恰好覆盖所有情形 → 无可利用路径; deepseek/ernie/豆包三家共识仍是误报(共识≠正确, 论文素材!) [AI单方暂判]
- 源码: `data/wild_raw/0x10e612f9c80ed35d74a6b34aaeb18db881ccb51e.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #76  `0x74e781098648c956fb661d1d480f3174b654e6f1`  (A-三方均判漏洞, 904 行)

- AI 判定: **真**
- 理由: _preValidatePurchase(L421-424)重写丢弃super与onlyWhileOpen时间门 → 撤售后仍可购币(deepseek机制实锤, zeppelin重写缺陷类) [AI单方暂判]
- 源码: `data/wild_raw/0x74e781098648c956fb661d1d480f3174b654e6f1.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #77  `0x7777777189c4e413bbe6ea9df6c2b4f34f53cdd3`  (A-三方均判漏洞, 470 行)

- AI 判定: **真**
- 理由: distribute L450按participant.balance(钱包实时ETH余额)而非投资额配发 → 3ETH帽内挪币即最大化配额, 与投入完全脱钩(deepseek机制实锤) [AI单方暂判]
- 源码: `data/wild_raw/0x7777777189c4e413bbe6ea9df6c2b4f34f53cdd3.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #78  `0xbdc9122bc38cad9fa2443843bee9901536ef6a96`  (A-三方均判漏洞, 294 行)

- AI 判定: **假**
- 理由: whitelist+minReq规则化设计; L203-205 未达标toGive=0但ETH没收属规则陷阱, 无攻击者获利路径 [AI单方暂判, 用户未标]
- 源码: `data/wild_raw/0xbdc9122bc38cad9fa2443843bee9901536ef6a96.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #79  `0xc9059beddc6b00535bd6221a064eac2a891b3eea`  (A-三方均判漏洞, 109 行)

- AI 判定: **真**
- 理由: release路径 token_reward.transfer 未查返回值(slither unchecked-transfer@100实锤) → 失败仍标已释放, 用户锁仓代币滞留 [AI单方暂判]
- 源码: `data/wild_raw/0xc9059beddc6b00535bd6221a064eac2a891b3eea.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #80  `0xca16790e9bb125392960e78befff1d4df4cb5b58`  (A-三方均判漏洞, 47 行)

- AI 判定: **真**
- 理由: blockhash(n-1)弱随机三模型+slither weak-prng同机制 → 中奖结果可预测操纵 [AI单方暂判]
- 源码: `data/wild_raw/0xca16790e9bb125392960e78befff1d4df4cb5b58.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #81  `0x19397c7fde68a3b33503d491cac89011a5d9a61f`  (A-三方均判漏洞, 304 行)

- AI 判定: **真**
- 理由: removeMember(L128-134)不清memberId → 被移除成员仍过onlyMembers(L83)继续投票提案(实锤) [AI单方暂判]
- 源码: `data/wild_raw/0x19397c7fde68a3b33503d491cac89011a5d9a61f.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #82  `0x30cc0e266cf33b8eac6a99cbd98e39b890cfd69b`  (A-三方均判漏洞, 171 行)

- AI 判定: **假**
- 理由: transfer/transferFrom 均有回绕检查(L115/L127) → kimi"检查无效"证伪; buy/sell溢出仅自伤; mintToken onlyOwner口径A [AI单方暂判, 用户未标]
- 源码: `data/wild_raw/0x30cc0e266cf33b8eac6a99cbd98e39b890cfd69b.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #83  `0x85ea0df59947bd97e592d9756e965c3f55fb6ebe`  (A-三方均判漏洞, 861 行)

- AI 判定: **假**
- 理由: kimi称回绕检查可被绕过系读反(a+b回绕后>a恒假=require拦截); transferERC20属管理员salvage口径A [AI单方暂判]
- 源码: `data/wild_raw/0x85ea0df59947bd97e592d9756e965c3f55fb6ebe.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #84  `0xa1997e5476538e841cdf0a5d0990bf09a4932675`  (A-三方均判漏洞, 352 行)

- AI 判定: **假**
- 理由: CEI违反属实但全用transfer(2300gas) → 重入不可行; "模式对但不可利用"典型 [AI单方暂判]
- 源码: `data/wild_raw/0xa1997e5476538e841cdf0a5d0990bf09a4932675.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #85  `0xbf051867fd87539d8bc1b32c45df99a4d00f8696`  (A-三方均判漏洞, 188 行)

- AI 判定: **假**
- 理由: deepseek指控的isRunning在本合约根本不存在(张冠李戴幻觉#10); 无紧停变量 [AI单方暂判]
- 源码: `data/wild_raw/0xbf051867fd87539d8bc1b32c45df99a4d00f8696.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #86  `0xc726ac92955fc07ad09c5af4827418f581e37017`  (A-三方均判漏洞, 165 行)

- AI 判定: **真**
- 理由: reset L58 leaderHash=sha3(block.timestamp) → 种子值本身即原像, 任何人零成本接管leader, 期满领走全部赏金; kimi的randomness机制判断正确
- 源码: `data/wild_raw/0xc726ac92955fc07ad09c5af4827418f581e37017.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #87  `0xdd007278b667f6bef52fd0a4c23604aa1f96039a`  (A-三方均判漏洞, 172 行)

- AI 判定: **真**
- 理由: buy/sell均无frozenAccount检查 → 冻结户仍可卖出换ETH(冻结绕过实锤, deepseek机制对) [AI单方暂判]
- 源码: `data/wild_raw/0xdd007278b667f6bef52fd0a4c23604aa1f96039a.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #88  `0x0aab7417de4f1b8255c7bcef24ffe5ad0e0441f9`  (A-三方均判漏洞, 399 行)

- AI 判定: **真**
- 理由: L175 _transferEther(msg.sender, tokenAmount)误传tokenAmount而非L171算好的etherAmount → 卖出得错额ETH(四家+源码一致实锤) [AI单方暂判]
- 源码: `data/wild_raw/0x0aab7417de4f1b8255c7bcef24ffe5ad0e0441f9.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #89  `0x1bcbc935b377432224b9050211edaaf67f184f0d`  (A-三方均判漏洞, 107 行)

- AI 判定: **真**
- 理由: L95 now+subExpiry: root owner可设超大值致回绕 → 注册即时过期可被二次买断覆盖先买家(deepseek机制实锤) [AI单方暂判]
- 源码: `data/wild_raw/0x1bcbc935b377432224b9050211edaaf67f184f0d.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #90  `0x349cfdbc2bdf230f90eb8755901f5d6de50d11e9`  (A-三方均判漏洞, 150 行)

- AI 判定: **真**
- 理由: createTokens L82 div截断: 付<0.0001ETH得0币且ETH归owner(L85), 无退款 → 用户资金损失路径真实
- 源码: `data/wild_raw/0x349cfdbc2bdf230f90eb8755901f5d6de50d11e9.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #91  `0x533ef0984b2faa227acc620c67cce12aa39cd8cd`  (A-三方均判漏洞, 198 行)

- AI 判定: **假**
- 理由: OwnedInterface空修饰器存在但ERC20Token(L105)继承的是带assert的真Owned → 死代码非活漏洞, kimi幻觉#7k [AI单方暂判]
- 源码: `data/wild_raw/0x533ef0984b2faa227acc620c67cce12aa39cd8cd.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #92  `0x8017f24a47c889b1ee80501ff84beb3c017edf0b`  (A-三方均判漏洞, 847 行)

- AI 判定: **假**
- 理由: 纯AVL数据结构库无资金路径; deepseek指针/豆包映射瑕疵属正确性问题非可利用漏洞 [AI单方暂判]
- 源码: `data/wild_raw/0x8017f24a47c889b1ee80501ff84beb3c017edf0b.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #93  `0x9c113186cc4c56697bbe40f7617ffdc66d41c7da`  (A-三方均判漏洞, 87 行)

- AI 判定: **真**
- 理由: burnFrom(L79-84)不扣减allowance → 被授权者可反复烧毁_from全部余额(实锤, SWC-105类) [AI单方暂判]
- 源码: `data/wild_raw/0x9c113186cc4c56697bbe40f7617ffdc66d41c7da.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #94  `0xb17694da33c2ac8b911850d823b32087a61bc9d2`  (A-三方均判漏洞, 256 行)

- AI 判定: **假**
- 理由: fallback L192-195状态先行L196 send=CEI合规(ernie对kimi错); mintToken onlyOwner口径A; doubao的mint溢出系管理员专属 [AI单方暂判, 用户未标]
- 源码: `data/wild_raw/0xb17694da33c2ac8b911850d823b32087a61bc9d2.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #95  `0xd29336390aa40680c69392fe0e71bb59985bdcbc`  (A-三方均判漏洞, 423 行)

- AI 判定: **假**
- 理由: 存在性反证: 该合约真实部署于链上 → 基类构造必然拿到非零cap(require(0>0)即部署回滚); 遮蔽仅致getter冗余; deepseek/ernie"基类得0"不成立 [AI单方暂判]
- 源码: `data/wild_raw/0xd29336390aa40680c69392fe0e71bb59985bdcbc.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #96  `0xd2d111c0f3cf09777815b71dd3cac9d435bd760c`  (A-三方均判漏洞, 84 行)

- AI 判定: **假**
- 理由: 修饰器(if==owner)_: 门控有效非owner体不执行; kimi"非owner可执行"幻觉#8k; 静默失败属UX非可利用 [AI单方暂判]
- 源码: `data/wild_raw/0xd2d111c0f3cf09777815b71dd3cac9d435bd760c.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #97  `0xf2956001f8cf0ff7ec7742a32f2040c81c65d4f2`  (A-三方均判漏洞, 356 行)

- AI 判定: **假**
- 理由: L291(balances-_value)>=balanceLocked 次序缺陷真, 但被父类transferFrom L176 require(_value<=balances)掩护 → 回绕路径不可达伤害, "双层防御"案例 [AI单方暂判]
- 源码: `data/wild_raw/0xf2956001f8cf0ff7ec7742a32f2040c81c65d4f2.sol`
- 复核: [ ] 确认   [ ] 改判 → ______

## #99  `0xb1a219e35ac1aab0ea8f7dae92b06142c1bff542`  (C-三方均判净, 233 行)

- AI 判定: **假**
- 理由: 标准ERC20+SafeMath; 豆包 transferFrom 未查返回值系幻觉#9(transferFrom本身就是转账)
- 源码: `data/wild_raw/0xb1a219e35ac1aab0ea8f7dae92b06142c1bff542.sol`
- 复核: [ ] 确认   [ ] 改判 → ______
