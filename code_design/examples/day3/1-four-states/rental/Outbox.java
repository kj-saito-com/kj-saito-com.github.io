package rental;

/** お客さんに、返信のメールを送る部品。 */
public interface Outbox {
    void send(Inquiry q, String text);
}
