import bcrypt

# Encriptar password
def hashed_pass(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())