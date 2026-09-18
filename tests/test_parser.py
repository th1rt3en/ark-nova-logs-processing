import unittest


from test_local import test_parse_log


class TestGetUserStats(unittest.TestCase):

    def setUp(self):
        self.result = dict()
        self.result["852321139"] = test_parse_log("852321139")
        self.result["710636324"] = test_parse_log("710636324")
        self.result["851610592"] = test_parse_log("851610592")
        self.result["852754803"] = test_parse_log("852754803")
        self.result["750491145"] = test_parse_log("750491145")
        self.result["790191492"] = test_parse_log("790191492")

    def test_snapping_handsize_token(self):
        data = [x for x in self.result["710636324"] if x["player_id"] == 94562096][0]
        self.assertEqual(data["project_rewards"][1]["reward"], "2-size")

    def test_venom(self):
        data = [x for x in self.result["851610592"] if x["player_id"] == 98938220][0]
        self.assertEqual(data["venom_history"][0], {
            "round": 5,
            "move": 379,
            "actions": [
                "Animals",
                "Sponsors"
            ]
        })

    def test_constrict(self):
        data = [x for x in self.result["750491145"] if x["player_id"] == 96669088][0]
        self.assertEqual(data["constriction_history"][0], {
            "round": 3,
            "move": 177,
            "actions": [
                "Association",
                "Sponsors1"
            ]
            })

    def test_hypnog(self):
        data = [x for x in self.result["852321139"] if x["player_id"] == 89962809][0]
        self.assertEqual(data["hypno_history"][0], {
            "round": 6,
            "move": 429,
            "action": "Association",
            "strength": 5,
            "x_token_spent": 2
        })
        data_2 = [x for x in self.result["852754803"] if x["player_id"] == 94778750][0]
        self.assertEqual(data_2["hypno_history"][0], {
            "round": 2,
            "move": 118,
            "action": "x-back",
            "strength": 0,
            "x_token_spent": 0
        })

    def test_marketing(self):
        data = [x for x in self.result["790191492"] if x["player_id"] == 90877045][0]
        self.assertEqual(data["marketing_sponsors_history"][0], {
            "round": 5,
            "move": 409,
            "discard": "Collared Mangabey",
            "card": "Landscape Gardener"
        })

if __name__ == "__main__":
    unittest.main()