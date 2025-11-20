# 测试代码
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
print("SHA256:", hashes.Hash(hashes.SHA256(), backend=default_backend()))