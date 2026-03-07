// AgroAgent Blockchain Integration Module
// Handles MetaMask wallet connection, contract interaction, and state management

const AgroBlockchain = {
    provider: null,
    signer: null,
    walletAddress: null,
    chainConfig: null,
    contracts: {},
    abis: {},
    ethers: null,

    // Sepolia chain config
    SEPOLIA_CHAIN_ID: '0xaa36a7', // 11155111 in hex
    SEPOLIA_CONFIG: {
        chainId: '0xaa36a7',
        chainName: 'Sepolia Testnet',
        nativeCurrency: { name: 'Sepolia ETH', symbol: 'ETH', decimals: 18 },
        rpcUrls: ['https://rpc.sepolia.org'],
        blockExplorerUrls: ['https://sepolia.etherscan.io']
    },

    // Localhost hardhat config
    LOCALHOST_CHAIN_ID: '0x539', // 1337 in hex
    LOCALHOST_CONFIG: {
        chainId: '0x539',
        chainName: 'Hardhat Localhost',
        nativeCurrency: { name: 'ETH', symbol: 'ETH', decimals: 18 },
        rpcUrls: ['http://127.0.0.1:8545'],
        blockExplorerUrls: []
    },

    /**
     * Initialize: load ethers.js dynamically and fetch contract config from backend
     */
    async init() {
        // Load ethers.js from CDN if not already loaded
        if (!window.ethers) {
            await this._loadScript('https://cdn.jsdelivr.net/npm/ethers@6.9.0/dist/ethers.umd.min.js');
        }
        this.ethers = window.ethers;

        // Load blockchain config from backend
        try {
            const res = await fetch('/api/blockchain/config');
            const data = await res.json();
            if (data.status === 'success') {
                this.chainConfig = data;
                this.abis = data.abis || {};
            }
        } catch (e) {
            console.log('Blockchain config not available yet:', e.message);
        }

        // Restore wallet from localStorage
        const savedWallet = localStorage.getItem('agro_wallet');
        if (savedWallet && window.ethereum) {
            try {
                const accounts = await window.ethereum.request({ method: 'eth_accounts' });
                if (accounts.length > 0 && accounts[0].toLowerCase() === savedWallet.toLowerCase()) {
                    await this.connectWallet(true); // silent reconnect
                }
            } catch (e) { /* wallet not connected */ }
        }

        // Listen for account/chain changes
        if (window.ethereum) {
            window.ethereum.on('accountsChanged', (accounts) => {
                if (accounts.length === 0) {
                    this.disconnect();
                } else {
                    this.walletAddress = accounts[0];
                    localStorage.setItem('agro_wallet', accounts[0]);
                    this._updateUI();
                }
            });
            window.ethereum.on('chainChanged', () => window.location.reload());
        }

        this._updateUI();
        return this;
    },

    /**
     * Connect MetaMask wallet
     */
    async connectWallet(silent = false) {
        if (!window.ethereum) {
            if (!silent) alert('MetaMask not detected. Please install MetaMask to use blockchain features.');
            return null;
        }

        try {
            // Request accounts
            const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
            if (accounts.length === 0) return null;

            this.walletAddress = accounts[0];
            localStorage.setItem('agro_wallet', accounts[0]);

            // Setup ethers provider + signer
            this.provider = new this.ethers.BrowserProvider(window.ethereum);
            this.signer = await this.provider.getSigner();

            // Link wallet to backend user account
            const token = localStorage.getItem('agro_token');
            if (token) {
                try {
                    await fetch('/api/blockchain/link-wallet', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
                        body: JSON.stringify({ wallet_address: this.walletAddress })
                    });
                } catch (e) { /* non-critical */ }
            }

            this._updateUI();
            
            if (!silent && typeof agroNotifications !== 'undefined') {
                agroNotifications.show('Wallet Connected', `${this.walletAddress.slice(0, 6)}...${this.walletAddress.slice(-4)}`, 'success');
            }

            return this.walletAddress;
        } catch (err) {
            if (!silent) console.error('Wallet connection failed:', err);
            return null;
        }
    },

    /**
     * Disconnect wallet
     */
    disconnect() {
        this.walletAddress = null;
        this.provider = null;
        this.signer = null;
        this.contracts = {};
        localStorage.removeItem('agro_wallet');
        this._updateUI();
    },

    /**
     * Switch to the correct network (Sepolia or localhost)
     */
    async switchNetwork() {
        if (!window.ethereum) return false;
        
        const targetChainId = this.chainConfig?.network?.chainId === 1337 
            ? this.LOCALHOST_CHAIN_ID 
            : this.SEPOLIA_CHAIN_ID;
        const chainConfig = this.chainConfig?.network?.chainId === 1337
            ? this.LOCALHOST_CONFIG
            : this.SEPOLIA_CONFIG;

        try {
            await window.ethereum.request({
                method: 'wallet_switchEthereumChain',
                params: [{ chainId: targetChainId }]
            });
            return true;
        } catch (err) {
            if (err.code === 4902) {
                try {
                    await window.ethereum.request({
                        method: 'wallet_addEthereumChain',
                        params: [chainConfig]
                    });
                    return true;
                } catch (addErr) {
                    console.error('Failed to add network:', addErr);
                    return false;
                }
            }
            console.error('Failed to switch network:', err);
            return false;
        }
    },

    /**
     * Get a contract instance for interaction
     */
    getContract(name) {
        if (this.contracts[name]) return this.contracts[name];
        if (!this.signer || !this.abis[name] || !this.chainConfig) return null;

        const contractMap = {
            'AgroIdentity': 'identity',
            'AgroMarketplace': 'marketplace',
            'AgroEscrow': 'escrow',
            'AgriCarbonCredit': 'carbon'
        };
        const key = contractMap[name];
        const address = this.chainConfig.contracts?.[key]?.address;
        if (!address || address === '0x0000000000000000000000000000000000000000') return null;

        const contract = new this.ethers.Contract(address, this.abis[name], this.signer);
        this.contracts[name] = contract;
        return contract;
    },

    /**
     * Register farmer on-chain (AgroIdentity.registerFarmer)
     */
    async registerFarmerOnChain(did, location, farmSize, cropSpecialties) {
        const contract = this.getContract('AgroIdentity');
        if (!contract) return { success: false, error: 'Contract not available. Deploy contracts first.' };

        try {
            const tx = await contract.registerFarmer(did, location, farmSize, cropSpecialties);
            const receipt = await tx.wait();
            return { success: true, txHash: receipt.hash, message: 'Farmer registered on-chain' };
        } catch (err) {
            return { success: false, error: err.reason || err.message };
        }
    },

    /**
     * List crop on-chain (AgroMarketplace.listCrop)
     */
    async listCropOnChain(cropType, quantity, pricePerKg, harvestDate, expiryDate, quality, location, organic, imageHash) {
        const contract = this.getContract('AgroMarketplace');
        if (!contract) return { success: false, error: 'Marketplace contract not available' };

        try {
            const priceWei = this.ethers.parseEther(String(pricePerKg));
            const tx = await contract.listCrop(
                cropType, quantity, priceWei,
                Math.floor(new Date(harvestDate).getTime() / 1000),
                Math.floor(new Date(expiryDate).getTime() / 1000),
                quality, location, organic, imageHash || ''
            );
            const receipt = await tx.wait();
            return { success: true, txHash: receipt.hash };
        } catch (err) {
            return { success: false, error: err.reason || err.message };
        }
    },

    /**
     * Get trust score from on-chain (AgroIdentity.getTrustScore)
     */
    async getTrustScoreOnChain(farmerAddress) {
        const contract = this.getContract('AgroIdentity');
        if (!contract) return null;

        try {
            const score = await contract.getTrustScore(farmerAddress || this.walletAddress);
            return Number(score);
        } catch (err) {
            console.log('On-chain trust score not available:', err.message);
            return null;
        }
    },

    /**
     * Get farmer profile from on-chain
     */
    async getFarmerProfileOnChain(farmerAddress) {
        const contract = this.getContract('AgroIdentity');
        if (!contract) return null;

        try {
            const [farmer, reputation] = await contract.getFarmerProfile(farmerAddress || this.walletAddress);
            return { farmer, reputation };
        } catch (err) {
            return null;
        }
    },

    /**
     * Get carbon credit balance (ERC20 balanceOf)
     */
    async getCarbonBalanceOnChain(address) {
        const contract = this.getContract('AgriCarbonCredit');
        if (!contract) return null;

        try {
            const balance = await contract.balanceOf(address || this.walletAddress);
            return Number(balance) / 1e6; // 6 decimals
        } catch (err) {
            return null;
        }
    },

    /**
     * Check if wallet is connected
     */
    isConnected() {
        return !!this.walletAddress;
    },

    /**
     * Get shortened wallet address for display
     */
    shortAddress() {
        if (!this.walletAddress) return '';
        return `${this.walletAddress.slice(0, 6)}...${this.walletAddress.slice(-4)}`;
    },

    /**
     * Update all wallet-related UI elements across the page
     */
    _updateUI() {
        // Update wallet buttons
        document.querySelectorAll('.wallet-connect-btn').forEach(btn => {
            if (this.walletAddress) {
                btn.innerHTML = `<i class="fa-solid fa-wallet"></i> ${this.shortAddress()}`;
                btn.classList.add('connected');
                btn.title = this.walletAddress;
            } else {
                btn.innerHTML = '<i class="fa-solid fa-wallet"></i> Connect Wallet';
                btn.classList.remove('connected');
                btn.title = 'Connect MetaMask';
            }
        });

        // Update wallet address displays
        document.querySelectorAll('.wallet-address-display').forEach(el => {
            el.textContent = this.walletAddress || 'Not connected';
        });

        // Show/hide wallet-required elements
        document.querySelectorAll('[data-requires-wallet]').forEach(el => {
            el.style.display = this.walletAddress ? '' : 'none';
        });
        document.querySelectorAll('[data-hide-when-wallet]').forEach(el => {
            el.style.display = this.walletAddress ? 'none' : '';
        });

        // Dispatch event for page-specific handlers
        window.dispatchEvent(new CustomEvent('walletChanged', { detail: { address: this.walletAddress } }));
    },

    /**
     * Load a script from URL
     */
    _loadScript(url) {
        return new Promise((resolve, reject) => {
            if (document.querySelector(`script[src="${url}"]`)) { resolve(); return; }
            const script = document.createElement('script');
            script.src = url;
            script.onload = resolve;
            script.onerror = reject;
            document.head.appendChild(script);
        });
    }
};

// Auto-initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => AgroBlockchain.init());
