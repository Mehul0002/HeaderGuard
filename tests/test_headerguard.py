import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from headerguard import HEADERS, check_cookies, check_headers


class HeaderGuardTest(unittest.TestCase):
    def test_all_present(self):
        self.assertEqual(check_headers({name: "x" for name in HEADERS})[2], 100)

    def test_none_present(self):
        self.assertEqual(check_headers({})[2], 0)

    def test_cookie_flags(self):
        self.assertEqual(len(check_cookies(["id=1; Path=/"])), 2)
        self.assertEqual(check_cookies(["id=1; Secure; HttpOnly"]), [])


if __name__ == "__main__":
    unittest.main()
