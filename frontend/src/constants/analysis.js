export const taskOptions = [
  { value: 'stats_mean', label: '联合均值', type: 'stats' },
  { value: 'stats_variance', label: '联合方差', type: 'stats' },
  { value: 'stats_frequency', label: '联合频数', type: 'frequency' },
  { value: 'correlation_pearson', label: '皮尔逊相关性', type: 'correlation' },
  { value: 'linear_regression', label: '联合线性回归', type: 'linear' },
  { value: 'logistic_regression', label: '联合逻辑回归', type: 'logistic' },
]

export const binaryReadyDatasetNames = ['adult_income', 'breast_cancer']
export const binaryReadyDatasets = new Set(binaryReadyDatasetNames)

export const datasetLabels = {
  diabetes: '糖尿病',
  adult_income: '成人收入',
  breast_cancer: '乳腺癌',
}

export const strategyLabels = {
  iid: 'IID（均匀分布）',
  non_iid: 'Non-IID（非均匀分布）',
}

export const fieldLabels = {
  diabetes: {
    age: '年龄',
    sex: '性别',
    bmi: 'BMI 指数',
    bp: '血压',
    s1: '血清指标 T-CHOL',
    s2: '血清指标 LDL',
    s3: '血清指标 HDL',
    s4: '血清指标 TCH',
    s5: '血清指标 LTG',
    s6: '血清指标 GLU',
    disease_progression: '疾病进展值',
  },
  adult_income: {
    age: '年龄',
    workclass: '工作类型',
    fnlwgt: '最终权重',
    education: '教育程度',
    education_num: '教育年限',
    marital_status: '婚姻状态',
    occupation: '职业',
    relationship: '家庭关系',
    race: '种族',
    sex: '性别',
    capital_gain: '资本收益',
    capital_loss: '资本损失',
    hours_per_week: '每周工时',
    native_country: '原籍国',
    income_label: '收入标签',
  },
  breast_cancer: {
    mean_radius: '均值半径',
    mean_texture: '均值纹理',
    mean_perimeter: '均值周长',
    mean_area: '均值面积',
    mean_smoothness: '均值平滑度',
    mean_compactness: '均值紧致度',
    mean_concavity: '均值凹度',
    mean_concave_points: '均值凹点',
    mean_symmetry: '均值对称性',
    mean_fractal_dimension: '均值分形维数',
    radius_error: '半径误差',
    texture_error: '纹理误差',
    perimeter_error: '周长误差',
    area_error: '面积误差',
    smoothness_error: '平滑度误差',
    compactness_error: '紧致度误差',
    concavity_error: '凹度误差',
    concave_points_error: '凹点误差',
    symmetry_error: '对称性误差',
    fractal_dimension_error: '分形维数误差',
    worst_radius: '最差半径',
    worst_texture: '最差纹理',
    worst_perimeter: '最差周长',
    worst_area: '最差面积',
    worst_smoothness: '最差平滑度',
    worst_compactness: '最差紧致度',
    worst_concavity: '最差凹度',
    worst_concave_points: '最差凹点',
    worst_symmetry: '最差对称性',
    worst_fractal_dimension: '最差分形维数',
    target: '诊断标签',
  },
}

export const taskBriefs = {
  stats_mean: {
    title: '联合均值',
    intro: '各参与方仅上报加密后的样本数与特征和，服务端完成密文聚合后统一解密。',
    encryptedObjects: '局部样本数、各特征局部求和',
  },
  stats_variance: {
    title: '联合方差',
    intro: '各参与方分别计算局部样本数、和、平方和，再对中间量进行 CKKS 加密。',
    encryptedObjects: '局部样本数、局部求和、局部平方和',
  },
  stats_frequency: {
    title: '联合频数',
    intro: '各参与方对每个类别计数后加密上传，聚合端只接触密文计数向量。',
    encryptedObjects: '每个类别的局部计数',
  },
  correlation_pearson: {
    title: '皮尔逊相关性',
    intro: '相关性通过六类加密统计量联合求解，不暴露任一参与方的原始样本。',
    encryptedObjects: 'count、sum_x、sum_y、sum_x2、sum_y2、sum_xy',
  },
  linear_regression: {
    title: '联合线性回归',
    intro: '每个参与方本地构造 X^T X 和 X^T y，中间矩阵向量经加密后统一聚合。',
    encryptedObjects: '局部 X^T X 向量、局部 X^T y 向量',
  },
  logistic_regression: {
    title: '联合逻辑回归',
    intro: '采用本地模拟多参与方的梯度下降，各方上传加密梯度和损失和。',
    encryptedObjects: '每轮局部梯度向量、局部损失和',
  },
}
