import unittest


from test_local import test_parse_log


class TestGetUserStats(unittest.TestCase):

    def setUp(self):
        self.result = dict()
        self.result["852321139"] = test_parse_log("852321139")
        self.result["710636324"] = test_parse_log("852321139")
        self.result["851610592"] = test_parse_log("851610592")
        self.result["852754803"] = test_parse_log("852754803")

    def test_snapping_handsize_token_handling(self):
        snap_token = [x for x in self.result["710636324"] if x["player_id"] == 94562096][0]
        self.assertEqual(snap_token["project_rewards"][1]["reward"], "2-size")

    def test_venom_handling(self):
        venom = [x for x in self.result["851610592"] if x["player_id"] == 98938220][0]
        self.assertEqual(venom["venom_history"][0], {
            "round": 5,
            "move": 379,
            "actions": [
                "Animals",
                "Sponsors"
            ]
        })

    def test_venom_handling(self):
        hypno = [x for x in self.result["852321139"] if x["player_id"] == 89962809][0]
        self.assertEqual(hypno["hypno_history"][0], {
            "round": 6,
            "move": 429,
            "action": "Association",
            "strength": "5",
            "x_token_spent": 2
        })
        hypno_2 = [x for x in self.result["852754803"] if x["player_id"] == 94778750][0]
        self.assertEqual(hypno["hypno_history"][0], {
            "round": 2,
            "move": 118,
            "action": "x-back",
            "strength": 0,
            "x_token_spent": 0
        })


if __name__ == "__main__":
    unittest.main()