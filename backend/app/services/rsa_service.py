import rsa
import os
import base64
from typing import Tuple


class RSAService:
    """RSA服务类，用于处理RSA密钥生成和加密解密"""
    
    # 密钥文件路径
    PRIVATE_KEY_PATH = "private_key.pem"
    PUBLIC_KEY_PATH = "public_key.pem"
    
    @classmethod
    def generate_keys(cls) -> Tuple[bytes, bytes]:
        """生成RSA密钥对"""
        # 生成2048位RSA密钥对
        (public_key, private_key) = rsa.newkeys(2048)
        
        # 保存密钥到文件
        with open(cls.PRIVATE_KEY_PATH, 'wb') as f:
            f.write(private_key.save_pkcs1())
        
        with open(cls.PUBLIC_KEY_PATH, 'wb') as f:
            f.write(public_key.save_pkcs1())
        
        return public_key, private_key
    
    @classmethod
    def get_public_key(cls) -> rsa.PublicKey:
        """获取公钥"""
        try:
            if not os.path.exists(cls.PUBLIC_KEY_PATH):
                cls.generate_keys()
            
            with open(cls.PUBLIC_KEY_PATH, 'rb') as f:
                public_key = rsa.PublicKey.load_pkcs1(f.read())
            
            return public_key
        except Exception as e:
            # 如果加载失败，重新生成密钥
            cls.generate_keys()
            with open(cls.PUBLIC_KEY_PATH, 'rb') as f:
                public_key = rsa.PublicKey.load_pkcs1(f.read())
            return public_key
    
    @classmethod
    def get_private_key(cls) -> rsa.PrivateKey:
        """获取私钥"""
        try:
            if not os.path.exists(cls.PRIVATE_KEY_PATH):
                cls.generate_keys()
            
            with open(cls.PRIVATE_KEY_PATH, 'rb') as f:
                private_key = rsa.PrivateKey.load_pkcs1(f.read())
            
            return private_key
        except Exception as e:
            # 如果加载失败，重新生成密钥
            cls.generate_keys()
            with open(cls.PRIVATE_KEY_PATH, 'rb') as f:
                private_key = rsa.PrivateKey.load_pkcs1(f.read())
            return private_key
    
    @classmethod
    def encrypt(cls, data: str) -> str:
        """使用公钥加密数据"""
        public_key = cls.get_public_key()
        encrypted = rsa.encrypt(data.encode('utf-8'), public_key)
        return base64.b64encode(encrypted).decode('utf-8')
    
    @classmethod
    def decrypt(cls, encrypted_data: str) -> str:
        """使用私钥解密数据"""
        private_key = cls.get_private_key()
        encrypted = base64.b64decode(encrypted_data)
        decrypted = rsa.decrypt(encrypted, private_key)
        return decrypted.decode('utf-8')
    
    @classmethod
    def get_public_key_pem(cls) -> str:
        """获取公钥的PEM格式"""
        public_key = cls.get_public_key()
        return public_key.save_pkcs1().decode('utf-8')
