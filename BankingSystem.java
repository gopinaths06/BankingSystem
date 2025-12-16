import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.security.SecureRandom;

// Main Banking Application
public class BankingSystem {
    
    public static void main(String[] args) {
        // Demo usage
        BankingService service = new BankingService();
        
        // Example fund transfer
        FundTransfer transfer = new FundTransfer(
            "savings123",
            "checking456",
            1500.00,
            TransferType.SAME_BANK,
            "Monthly transfer"
        );
        
        TransactionResult result = service.processTransfer(transfer);
        System.out.println("Transfer Result: " + result);
        
        // Example card operations
        CreditCardService cardService = new CreditCardService();
        CreditCard card = cardService.getCardByNumber("9876");
        System.out.println("Card Status: " + card);
    }
}

// Transfer Type Enum
enum TransferType {
    SAME_BANK,
    DIFFERENT_BANK
}

// Transaction Status Enum
enum TransactionStatus {
    PENDING,
    COMPLETED,
    FAILED,
    CANCELLED
}

// Card Status Enum
enum CardStatus {
    ACTIVE,
    BLOCKED,
    EXPIRED,
    CLOSED
}

// Fund Transfer Model
class FundTransfer {
    private String fromAccount;
    private String toAccount;
    private double amount;
    private TransferType transferType;
    private String description;
    private String beneficiaryName;
    private String bankName;
    private String ifscCode;
    private LocalDateTime timestamp;
    
    // Constructor for same bank transfer
    public FundTransfer(String fromAccount, String toAccount, double amount, 
                       TransferType transferType, String description) {
        this.fromAccount = fromAccount;
        this.toAccount = toAccount;
        this.amount = amount;
        this.transferType = transferType;
        this.description = description;
        this.timestamp = LocalDateTime.now();
    }
    
    // Constructor for different bank transfer
    public FundTransfer(String fromAccount, String toAccount, double amount,
                       TransferType transferType, String description,
                       String beneficiaryName, String bankName, String ifscCode) {
        this(fromAccount, toAccount, amount, transferType, description);
        this.beneficiaryName = beneficiaryName;
        this.bankName = bankName;
        this.ifscCode = ifscCode;
    }
    
    // Getters
    public String getFromAccount() { return fromAccount; }
    public String getToAccount() { return toAccount; }
    public double getAmount() { return amount; }
    public TransferType getTransferType() { return transferType; }
    public String getDescription() { return description; }
    public String getBeneficiaryName() { return beneficiaryName; }
    public String getBankName() { return bankName; }
    public String getIfscCode() { return ifscCode; }
    public LocalDateTime getTimestamp() { return timestamp; }
}

// Transaction Result Model
class TransactionResult {
    private String transactionId;
    private TransactionStatus status;
    private String message;
    private LocalDateTime timestamp;
    private double amount;
    
    public TransactionResult(String transactionId, TransactionStatus status, 
                           String message, double amount) {
        this.transactionId = transactionId;
        this.status = status;
        this.message = message;
        this.amount = amount;
        this.timestamp = LocalDateTime.now();
    }
    
    // Getters
    public String getTransactionId() { return transactionId; }
    public TransactionStatus getStatus() { return status; }
    public String getMessage() { return message; }
    public LocalDateTime getTimestamp() { return timestamp; }
    public double getAmount() { return amount; }
    
    @Override
    public String toString() {
        DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
        return String.format("Transaction ID: %s, Status: %s, Amount: $%.2f, Time: %s, Message: %s",
                           transactionId, status, amount, timestamp.format(formatter), message);
    }
}

// Banking Service
class BankingService {
    private SecureRandom random = new SecureRandom();
    
    // Process fund transfer
    public TransactionResult processTransfer(FundTransfer transfer) {
        try {
            // Validate transfer
            if (!validateTransfer(transfer)) {
                return new TransactionResult(
                    generateTransactionId(),
                    TransactionStatus.FAILED,
                    "Transfer validation failed",
                    transfer.getAmount()
                );
            }
            
            // Check account balance (simulated)
            if (!checkBalance(transfer.getFromAccount(), transfer.getAmount())) {
                return new TransactionResult(
                    generateTransactionId(),
                    TransactionStatus.FAILED,
                    "Insufficient balance",
                    transfer.getAmount()
                );
            }
            
            // Process transfer based on type
            if (transfer.getTransferType() == TransferType.SAME_BANK) {
                return processSameBankTransfer(transfer);
            } else {
                return processDifferentBankTransfer(transfer);
            }
            
        } catch (Exception e) {
            return new TransactionResult(
                generateTransactionId(),
                TransactionStatus.FAILED,
                "Transfer failed: " + e.getMessage(),
                transfer.getAmount()
            );
        }
    }
    
    // Process same bank transfer
    private TransactionResult processSameBankTransfer(FundTransfer transfer) {
        // Simulate processing delay
        try {
            Thread.sleep(1000);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        
        // Debit from source account
        debitAccount(transfer.getFromAccount(), transfer.getAmount());
        
        // Credit to destination account
        creditAccount(transfer.getToAccount(), transfer.getAmount());
        
        String transactionId = generateTransactionId();
        logTransaction(transactionId, transfer);
        
        return new TransactionResult(
            transactionId,
            TransactionStatus.COMPLETED,
            "Transfer completed successfully",
            transfer.getAmount()
        );
    }
    
    // Process different bank transfer
    private TransactionResult processDifferentBankTransfer(FundTransfer transfer) {
        // Simulate processing delay (longer for different bank)
        try {
            Thread.sleep(2000);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        
        // Validate beneficiary details
        if (!validateBeneficiary(transfer.getBeneficiaryName(), 
                                transfer.getBankName(), 
                                transfer.getIfscCode())) {
            return new TransactionResult(
                generateTransactionId(),
                TransactionStatus.FAILED,
                "Invalid beneficiary details",
                transfer.getAmount()
            );
        }
        
        // Debit from source account
        debitAccount(transfer.getFromAccount(), transfer.getAmount());
        
        // Process through clearing system (simulated)
        processThroughNEFT(transfer);
        
        String transactionId = generateTransactionId();
        logTransaction(transactionId, transfer);
        
        return new TransactionResult(
            transactionId,
            TransactionStatus.COMPLETED,
            "Transfer initiated successfully. Beneficiary will receive funds within 24 hours.",
            transfer.getAmount()
        );
    }
    
    // Validation methods
    private boolean validateTransfer(FundTransfer transfer) {
        if (transfer.getAmount() <= 0) {
            return false;
        }
        if (transfer.getFromAccount() == null || transfer.getFromAccount().isEmpty()) {
            return false;
        }
        if (transfer.getToAccount() == null || transfer.getToAccount().isEmpty()) {
            return false;
        }
        return true;
    }
    
    private boolean validateBeneficiary(String name, String bank, String ifsc) {
        return name != null && !name.isEmpty() &&
               bank != null && !bank.isEmpty() &&
               ifsc != null && ifsc.length() >= 6;
    }
    
    private boolean checkBalance(String accountNumber, double amount) {
        // Simulated balance check
        // In real app, query database for account balance
        return true; // Assume sufficient balance for demo
    }
    
    // Account operations (simulated)
    private void debitAccount(String accountNumber, double amount) {
        System.out.println("Debiting $" + amount + " from account " + accountNumber);
        // In real app, update database
    }
    
    private void creditAccount(String accountNumber, double amount) {
        System.out.println("Crediting $" + amount + " to account " + accountNumber);
        // In real app, update database
    }
    
    private void processThroughNEFT(FundTransfer transfer) {
        System.out.println("Processing through NEFT/RTGS system...");
        // In real app, integrate with banking network
    }
    
    // Utility methods
    private String generateTransactionId() {
        return "TXN" + System.currentTimeMillis() + 
               String.format("%04d", random.nextInt(10000));
    }
    
    private void logTransaction(String transactionId, FundTransfer transfer) {
        System.out.println("Transaction logged: " + transactionId);
        // In real app, save to database with encryption
    }
}

// Credit Card Model
class CreditCard {
    private String cardNumber;
    private String cardType;
    private double creditLimit;
    private double availableBalance;
    private CardStatus status;
    private LocalDateTime expiryDate;
    
    public CreditCard(String cardNumber, String cardType, double creditLimit, 
                     double availableBalance, CardStatus status) {
        this.cardNumber = cardNumber;
        this.cardType = cardType;
        this.creditLimit = creditLimit;
        this.availableBalance = availableBalance;
        this.status = status;
        this.expiryDate = LocalDateTime.now().plusYears(3);
    }
    
    // Getters and setters
    public String getCardNumber() { return cardNumber; }
    public String getCardType() { return cardType; }
    public double getCreditLimit() { return creditLimit; }
    public double getAvailableBalance() { return availableBalance; }
    public CardStatus getStatus() { return status; }
    public void setStatus(CardStatus status) { this.status = status; }
    public LocalDateTime getExpiryDate() { return expiryDate; }
    
    @Override
    public String toString() {
        return String.format("%s Card - %s, Limit: $%.2f, Available: $%.2f, Status: %s",
                           cardType, maskCardNumber(cardNumber), 
                           creditLimit, availableBalance, status);
    }
    
    private String maskCardNumber(String cardNumber) {
        if (cardNumber.length() <= 4) return cardNumber;
        return "**** **** **** " + cardNumber.substring(cardNumber.length() - 4);
    }
}

// Credit Card Service
class CreditCardService {
    private Map<String, CreditCard> cardDatabase = new HashMap<>();
    
    public CreditCardService() {
        // Initialize with sample cards
        cardDatabase.put("9876", new CreditCard("9876", "Platinum", 
                                               25000.00, 18500.00, CardStatus.ACTIVE));
        cardDatabase.put("5432", new CreditCard("5432", "Gold", 
                                               10000.00, 9200.00, CardStatus.ACTIVE));
    }
    
    // Get card by number
    public CreditCard getCardByNumber(String cardNumber) {
        return cardDatabase.get(cardNumber);
    }
    
    // Block card
    public boolean blockCard(String cardNumber, String reason) {
        CreditCard card = cardDatabase.get(cardNumber);
        if (card != null && card.getStatus() == CardStatus.ACTIVE) {
            card.setStatus(CardStatus.BLOCKED);
            logCardAction(cardNumber, "BLOCKED", reason);
            sendNotification(cardNumber, "Your card has been blocked");
            return true;
        }
        return false;
    }
    
    // View card details
    public Map<String, Object> getCardDetails(String cardNumber) {
        CreditCard card = cardDatabase.get(cardNumber);
        if (card == null) {
            return null;
        }
        
        Map<String, Object> details = new HashMap<>();
        details.put("cardNumber", card.getCardNumber());
        details.put("cardType", card.getCardType());
        details.put("creditLimit", card.getCreditLimit());
        details.put("availableBalance", card.getAvailableBalance());
        details.put("status", card.getStatus());
        details.put("expiryDate", card.getExpiryDate());
        
        return details;
    }
    
    // Get statements
    public List<Map<String, Object>> getStatements(String cardNumber, int months) {
        List<Map<String, Object>> statements = new ArrayList<>();
        
        // Simulated statement data
        for (int i = 0; i < months; i++) {
            Map<String, Object> statement = new HashMap<>();
            statement.put("month", LocalDateTime.now().minusMonths(i));
            statement.put("totalSpent", 1000.0 + (i * 200));
            statement.put("minimumDue", 50.0 + (i * 10));
            statement.put("dueDate", LocalDateTime.now().plusDays(15));
            statements.add(statement);
        }
        
        return statements;
    }
    
    // Apply for new card
    public String applyForCard(String applicantName, String cardType, double income) {
        // Validate application
        if (income < 20000) {
            return "Application rejected: Minimum income requirement not met";
        }
        
        String applicationId = "APP" + System.currentTimeMillis();
        
        // Process application (simulated)
        System.out.println("Processing card application for: " + applicantName);
        System.out.println("Card Type: " + cardType);
        System.out.println("Application ID: " + applicationId);
        
        return "Application submitted successfully. Application ID: " + applicationId;
    }
    
    // Helper methods
    private void logCardAction(String cardNumber, String action, String reason) {
        System.out.println(String.format("Card Action - Number: %s, Action: %s, Reason: %s, Time: %s",
                                       cardNumber, action, reason, LocalDateTime.now()));
    }
    
    private void sendNotification(String cardNumber, String message) {
        System.out.println("Sending notification for card " + cardNumber + ": " + message);
        // In real app, send SMS/Email
    }
}