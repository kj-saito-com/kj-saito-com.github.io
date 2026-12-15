package rental;

/** 前払いの残高が足りないことを知らせる例外。 */
public class InsufficientBalanceException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InsufficientBalanceException() {
        super("前払いの残高が足りません");
    }
}
