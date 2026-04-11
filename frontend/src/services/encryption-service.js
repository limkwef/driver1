import JSEncrypt from 'jsencrypt'

class EncryptionService {
  /**
   * 获取RSA公钥
   * @returns {Promise<string>} 公钥PEM字符串
   */
  static async getPublicKey() {
    try {
      const response = await fetch('http://127.0.0.1:8000/auth/public-key')
      if (!response.ok) {
        throw new Error('获取公钥失败')
      }
      const data = await response.json()
      return data.public_key
    } catch (error) {
      console.error('获取公钥错误:', error)
      throw error
    }
  }

  /**
   * 使用RSA公钥加密数据
   * @param {string} publicKey - RSA公钥PEM字符串
   * @param {string} data - 要加密的数据
   * @returns {string} 加密后的数据（Base64编码）
   */
  static rsaEncrypt(publicKey, data) {
    const encrypt = new JSEncrypt()
    encrypt.setPublicKey(publicKey)
    return encrypt.encrypt(data)
  }

  /**
   * 生成随机AES密钥
   * @param {number} length - 密钥长度（字节）
   * @returns {Uint8Array} 随机密钥
   */
  static generateAesKey(length = 32) {
    return crypto.getRandomValues(new Uint8Array(length))
  }

  /**
   * 生成随机IV
   * @param {number} length - IV长度（字节）
   * @returns {Uint8Array} 随机IV
   */
  static generateIV(length = 12) {
    return crypto.getRandomValues(new Uint8Array(length))
  }

  /**
   * 使用AES-GCM加密数据
   * @param {Uint8Array} key - AES密钥
   * @param {Uint8Array} iv - 初始化向量
   * @param {string} plaintext - 明文
   * @returns {Promise<Uint8Array>} 加密后的数据
   */
  static async aesEncrypt(key, iv, plaintext) {
    const encoder = new TextEncoder()
    const data = encoder.encode(plaintext)
    
    const algorithm = {
      name: 'AES-GCM',
      iv: iv
    }
    
    const cryptoKey = await crypto.subtle.importKey(
      'raw',
      key,
      algorithm,
      false,
      ['encrypt']
    )
    
    return await crypto.subtle.encrypt(algorithm, cryptoKey, data)
  }

  /**
   * 将Uint8Array转换为Base64字符串
   * @param {Uint8Array} array - 字节数组
   * @returns {string} Base64编码字符串
   */
  static arrayBufferToBase64(array) {
    return btoa(String.fromCharCode.apply(null, new Uint8Array(array)))
  }

  /**
   * 构建加密登录数据
   * @param {string} username - 用户名
   * @param {string} password - 密码
   * @returns {Promise<Object>} 加密后的登录数据
   */
  static async buildEncryptedLoginData(username, password) {
    try {
      // 获取RSA公钥
      const publicKey = await this.getPublicKey()
      
      // 生成AES密钥和IV
      const aesKey = this.generateAesKey()
      const iv = this.generateIV()
      
      // 加密密码
      const encryptedPassword = await this.aesEncrypt(aesKey, iv, password)
      
      // 使用RSA公钥加密AES密钥
      const encodedAesKey = this.arrayBufferToBase64(aesKey)
      const encryptedAesKey = this.rsaEncrypt(publicKey, encodedAesKey)
      
      // 构建登录数据
      return {
        username: username,
        encrypted_password: this.arrayBufferToBase64(encryptedPassword),
        encrypted_aes_key: encryptedAesKey,
        iv: this.arrayBufferToBase64(iv),
        timestamp: Date.now(),
        nonce: Math.random().toString(36).substring(2)
      }
    } catch (error) {
      console.error('构建加密登录数据错误:', error)
      throw error
    }
  }
}

export default EncryptionService
