import random
import string


# pour generer les keys a mettre dans keys.txt

def generate_key():
    return ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(18))

keys = [generate_key() for _ in range(100000)]

for key in keys:
    print(key)