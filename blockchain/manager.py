import os
import requests
from web3 import Web3
from dotenv import load_dotenv
from blockchain.protocols import DeFiProtocolManager

load_dotenv()

class BlockchainManager:
    def __init__(self):
        # Default to Cloudflare public RPC if not provided
        self.provider_url = os.getenv("WEB3_PROVIDER_URL", "https://cloudflare-eth.com")
        self.private_key = os.getenv("PRIVATE_KEY")
        self.w3 = Web3(Web3.HTTPProvider(self.provider_url))
        self.protocol_manager = DeFiProtocolManager(self.w3)
        
        if self.private_key:
            try:
                self.account = self.w3.eth.account.from_key(self.private_key)
                self.address = self.account.address
            except Exception as e:
                print(f"Warning: Invalid private key. Error: {e}")
                self.address = None
        else:
            self.address = "0x000000000000000000000000000000000000dEaD" # Simulation Address

    def is_connected(self):
        return self.w3.is_connected()

    def get_onchain_portfolio(self):
        """
        Discover the user's on-chain positions across DeFi protocols.
        """
        eth_balance = self.get_balance()
        # Mock balance for simulation if no private key is provided
        if not self.private_key:
            eth_balance = 1.5 # 1.5 ETH for simulation
            
        aave_data = self.protocol_manager.get_aave_user_account_data(self.address)
        lido_apr = self.protocol_manager.get_lido_apr()
        
        return {
            "wallet": {
                "address": self.address,
                "eth_balance": eth_balance,
                "usdc_balance": 500.0 # Simulated USDC
            },
            "protocols": {
                "Aave": {
                    "deposited_collateral": aave_data["total_collateral_eth"] if aave_data["total_collateral_eth"] > 0 else 0.5, # Mock 0.5 ETH collateral
                    "current_debt": aave_data["total_debt_eth"],
                    "health_factor": aave_data["health_factor"] if aave_data["health_factor"] > 0 else 2.5 # Mock healthy factor
                },
                "Lido": {
                    "apr": lido_apr,
                    "staked_eth": 0.0 # Simulated
                }
            }
        }

    def get_balance(self, address=None):
        if not address:
            address = self.address
        if not address:
            return 0.0
        try:
            balance_wei = self.w3.eth.get_balance(address)
            return float(self.w3.from_wei(balance_wei, 'ether'))
        except Exception:
            return 0.0

    def send_transaction(self, to_address, amount_eth):
        if not self.private_key:
            raise ValueError("Private key not configured")
        
        nonce = self.w3.eth.get_transaction_count(self.address)
        tx = {
            'nonce': nonce,
            'to': to_address,
            'value': self.w3.to_wei(amount_eth, 'ether'),
            'gas': 21000,
            'gasPrice': self.w3.eth.gas_price,
            'chainId': self.w3.eth.chain_id
        }
        
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        return self.w3.to_hex(tx_hash)

    def get_gas_price(self):
        """
        Fetch current Ethereum gas price in Gwei.
        """
        try:
            gas_price_wei = self.w3.eth.gas_price
            return float(self.w3.from_wei(gas_price_wei, 'gwei'))
        except Exception as e:
            # Fallback to a safe default if RPC fails
            # print(f"Error fetching gas price: {e}")
            return 20.0 # Default to a reasonable 20 Gwei if unknown

    def get_market_data(self, coin_id="ethereum"):
        """
        Fetch real market data from CoinGecko API.
        """
        try:
            url = f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids={coin_id}&order=market_cap_desc&per_page=1&page=1&sparkline=false"
            response = requests.get(url)
            data_list = response.json()
            if not data_list:
                raise ValueError(f"No data found for {coin_id}")
            data = data_list[0]
            
            gas_price = self.get_gas_price()
            
            return {
                "coin_id": coin_id,
                "symbol": data["symbol"].upper(),
                "price": data["current_price"],
                "market_cap": data["market_cap"],
                "volume_24h": data["total_volume"],
                "change_24h": data["price_change_percentage_24h"],
                "high_24h": data["high_24h"],
                "low_24h": data["low_24h"],
                "gas_price_gwei": gas_price
            }
        except Exception as e:
            print(f"Error fetching market data for {coin_id}: {e}")
            return {
                "coin_id": coin_id,
                "symbol": coin_id.upper()[:3],
                "price": 0.0,
                "error": str(e)
            }
