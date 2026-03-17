class Team:
    def __init__(self, team_id, miners):
        self.team_id = team_id
        self.miners = miners

    @property
    def score(self):
        return sum(m.score for m in self.miners)

    def active_miners(self):
        return [m for m in self.miners if m.is_active()]
