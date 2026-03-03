# DAO Agent: Decentralized Governance for Digital Co-operatives

class DAOAgent:
    def __init__(self):
        self.proposals = [
            {
                "id": 1,
                "proposer": "system",
                "title": "Collective Seed Purchase",
                "description": "Bulk purchase of high-yield maize seeds.",
                "votes_for": 12,
                "votes_against": 2,
                "status": "Active"
            }
        ]

    async def create_proposal(self, farmer_id, title, description):
        """
        Creates a new governance proposal for the co-operative.
        """
        proposal = {
            "id": len(self.proposals) + 1,
            "proposer": farmer_id,
            "title": title,
            "description": description,
            "votes_for": 0,
            "votes_against": 0,
            "status": "Active"
        }
        self.proposals.append(proposal)
        return proposal

    async def cast_vote(self, proposal_id, farmer_id, support=True):
        """
        Simulates on-chain voting for a proposal.
        """
        for p in self.proposals:
            if p["id"] == proposal_id:
                if support: p["votes_for"] += 1
                else: p["votes_against"] += 1
                return {"status": "Vote Recorded", "new_tally": p}
        return {"error": "Proposal not found"}

    async def fetch_proposals(self):
        return self.proposals
