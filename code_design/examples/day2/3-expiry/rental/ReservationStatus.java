package rental;

/** 予約の状態。 */
public enum ReservationStatus {
    /** 仮予約：枠を押さえただけ */
    TENTATIVE,
    /** 確定：利用者が確定の操作をした */
    CONFIRMED,
    /** 取消 */
    CANCELLED
}
