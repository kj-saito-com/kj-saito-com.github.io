package rental.strategy;

import java.time.LocalTime;
import rental.Reservation;
import rental.ReservationStatus;

/** 予約の確定・取消・延長。支払いの処理を先に呼び、成功してから、予約を変える。 */
public class ReservationService {
    private final Payments payments;

    public ReservationService(Payments payments) {
        this.payments = payments;
    }

    /** 仮予約を確定する。 */
    public void confirm(Reservation r) {
        requireStatus(r, ReservationStatus.TENTATIVE);
        payments.forMethod(r.paymentMethod()).onConfirm(r);
        r.setStatus(ReservationStatus.CONFIRMED);
    }

    /** 確定した予約を、利用の前に取り消す。 */
    public void cancel(Reservation r, int cancelFee) {
        requireStatus(r, ReservationStatus.CONFIRMED);
        payments.forMethod(r.paymentMethod()).onCancel(r, cancelFee);
        r.setStatus(ReservationStatus.CANCELLED);
    }

    /** 利用の当日に、終了時刻を延ばす。 */
    public void extend(Reservation r, LocalTime newEnd, int extraPrice) {
        requireStatus(r, ReservationStatus.CONFIRMED);
        payments.forMethod(r.paymentMethod()).onExtend(r, extraPrice);
        r.addExtraCharge(extraPrice);
        r.setEnd(newEnd);
    }

    private static void requireStatus(Reservation r, ReservationStatus expected) {
        if (r.status() != expected) {
            throw new IllegalStateException("この操作ができる状態ではありません：" + r.status());
        }
    }
}
