#!/usr/bin/python3
import gnupg
from mastodon import Mastodon

class MastodonBot:
    def __init__(self, instance_url, client_secret_path, user_secret_path):
        self.instance_url = instance_url
        self.client_secret_path = client_secret_path
        self.user_secret_path = user_secret_path

        # Initialize GPG for decryption
        self.gpg = gnupg.GPG()

        # Decrypt the 'client.secret.gpg' file
        with open(self.client_secret_path, 'rb') as client_file:
            decrypted_client = self.gpg.decrypt(client_file.read())

        if not decrypted_client.ok:
            print("Failed to decrypt the client.secret file.")
            exit(1)

        # Get the client ID and client secret from the decrypted content
        self.client_id, self.client_secret = decrypted_client.data.decode('utf-8').splitlines()

        # Decrypt the 'user.secret.gpg' file
        with open(self.user_secret_path, 'rb') as user_file:
            decrypted_user = self.gpg.decrypt(user_file.read())

        if not decrypted_user.ok:
            print("Failed to decrypt the user.secret file.")
            exit(1)

        # Get the access token from the decrypted content
        self.access_token = decrypted_user.data.decode('utf-8').strip()

        # Initialize the Mastodon instance using client credentials
        self.mastodon = Mastodon(
            client_id=self.client_id,
            client_secret=self.client_secret,
            api_base_url=self.instance_url
        )

        # Authenticate with the access token
        self.mastodon.access_token = self.access_token

    def post_to_mastodon(self, message):
        try:
            self.mastodon.toot(message)
            print(f"Successfully posted: {message}")
        except Exception as e:
            print(f"Error posting to Mastodon: {e}")
            raise
