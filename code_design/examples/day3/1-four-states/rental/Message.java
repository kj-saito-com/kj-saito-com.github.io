package rental;

import java.time.LocalDateTime;

/** 問い合わせに追記した、やり取りの1件。 */
public record Message(String text, LocalDateTime at) {
}
