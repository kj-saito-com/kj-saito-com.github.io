package rental;

import java.util.HashMap;
import java.util.Map;

/** 前払いの残高の台帳。お客さんごとに、残高を円で持つ。 */
public class PrepaidLedger {
    private final Map<Customer, Integer> balances = new HashMap<>();

    public int balanceOf(Customer customer) {
        return balances.getOrDefault(customer, 0);
    }

    /** 残高を増やす（入金、取消で戻す分）。 */
    public void deposit(Customer customer, int amount) {
        balances.put(customer, balanceOf(customer) + amount);
    }

    // 残高から引く
    public void withdraw(Customer customer, int amount) {
        int balance = balanceOf(customer);
        if (balance < amount) {
            // 足りなければ、残高を変えずに、
            // 例外を投げて止まる
            throw new InsufficientBalanceException();
        }
        balances.put(customer, balance - amount);
    }
}
