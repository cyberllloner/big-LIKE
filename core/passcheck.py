"""Judges only whether a password is 'easy'. It is never stored, printed or sent."""
COMMON = {
    "password", "passw0rd", "pass1234", "qwerty", "qwerty123", "qwertyuiop", "asdfgh", "asdfghjkl",
    "zxcvbnm", "admin", "administrator", "root", "toor", "sudo", "letmein", "welcome", "iloveyou",
    "abc123", "1q2w3e", "1q2w3e4r", "qazwsx", "monkey", "dragon", "master", "login", "linux", "ubuntu",
}


def _sequence(s):
    d = [ord(b) - ord(a) for a, b in zip(s, s[1:])]
    return all(x == 1 for x in d) or all(x == -1 for x in d)


def is_weak(pw):
    low = pw.lower()
    if len(pw) < 6 or low in COMMON or len(set(low)) == 1 or _sequence(low):
        return True
    if low.isdigit() and len(low) < 10:
        return True
    return False
