package rental;

import java.time.LocalDateTime;

/** お客さんから届いたメール。receivedAt は、受信した日時。 */
public record Mail(Customer from, String body, LocalDateTime receivedAt) {
}
