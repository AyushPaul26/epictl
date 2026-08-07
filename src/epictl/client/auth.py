class EpiCtlAuth:
    def test_auth(self) -> bool:
        """Test the authentication credentials.

        Returns:
            True if the authentication credentials are valid, False otherwise.
        """

        payload = {
            "sources": "",
        }
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/{self.config['company']}/Ice.BO.BpMethodSvc/GetDirectiveGroups",
            json=payload,
        )
        return response
