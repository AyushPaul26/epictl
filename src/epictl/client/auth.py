import json
class EpiCtlAuth:

    def test_auth(self) -> bool:
        """Test the authentication credentials.

        Returns:
            True if the authentication credentials are valid, False otherwise.
        """
        
        # use the session to test the authentication credentials
        payload = {
            "sources": "",
        }
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetDirectiveGroups",
            json=payload,
        )
        print(response.status_code)
        return response