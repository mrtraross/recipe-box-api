from password_utils import hash_password, verify_password

pwd = "example-password-123"
h = hash_password(pwd)
print("HASH:", h)

print("correct?", verify_password(h, "example-password-123"))
print("wrong?", verify_password(h, "totally-wrong-password"))