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

    /** 残高から引く。足りなければ、何も変えずに例外を投げる。 */
    public void withdraw(Customer customer, int amount) {
        int balance = balanceOf(customer);
        if (balance < amount) {
            throw new IllegalStateException("前払いの残高が足りません");
        }
        balances.put(customer, balance - amount);
    }
}
