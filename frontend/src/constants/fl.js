export const flDatasetNames = ['california_housing', 'bike_sharing']

export const flTaskBrief = {
  title: 'FedAvg 联邦学习',
  intro: '各参与方本地计算梯度，使用 CKKS 同态加密后上传，服务端对密文梯度执行加法聚合（FedAvg 加权平均），解密后更新全局模型。',
  encryptedObjects: '每轮局部梯度向量、本地样本数',
}
