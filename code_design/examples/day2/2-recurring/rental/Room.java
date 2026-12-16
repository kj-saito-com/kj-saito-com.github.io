package rental;

/** 会議室。freeCancelDays は、利用日の何日前まで、無料で取り消せるか。 */
public record Room(String name, int freeCancelDays) {
}
