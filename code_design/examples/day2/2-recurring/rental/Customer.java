package rental;

/** 予約したお客さん（法人）。cardToken は、カード会社に登録したカードを表す文字列。 */
public record Customer(String name, String cardToken) {
}
