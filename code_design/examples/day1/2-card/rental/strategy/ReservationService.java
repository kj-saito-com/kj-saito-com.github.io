package rental.strategy;

import java.time.LocalTime;
import java.util.Map;

import rental.PaymentMethod;
import rental.Reservation;
import rental.ReservationStatus;

/** 予約の確定・取消・延長。支払いの処理を先に呼び、成功してから、予約を変える。 */
public class ReservationService {
    // 支払い方法と、その処理をする部品の対応
    private final Map<PaymentMethod, Payment> payments;

    public ReservationService(Map<PaymentMethod, Payment> payments) {
        this.payments = payments;
    }

    // 仮予約を確定する
    public void confirm(Reservation r) {
        // 仮予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.TENTATIVE);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onConfirm(r);
        // 成功したら、予約を確定にする
        r.setStatus(ReservationStatus.CONFIRMED);
    }

    // 確定した予約を、利用の前に取り消す
    public void cancel(Reservation r, int cancelFee) {
        // 確定した予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.CONFIRMED);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onCancel(r, cancelFee);
        // 成功したら、予約を取消にする
        r.setStatus(ReservationStatus.CANCELLED);
    }

    // 利用の当日に、終了時刻を延ばす
    public void extend(Reservation r, LocalTime newEnd, int extraPrice) {
        // 確定した予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.CONFIRMED);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onExtend(r, extraPrice);
        // 成功したら、追加料金と終了時刻を変える
        r.addExtraCharge(extraPrice);
        r.setEnd(newEnd);
    }

    private static void requireStatus(Reservation r, ReservationStatus expected) {
        if (r.status() != expected) {
            throw new IllegalStateException("この操作ができる状態ではありません：" + r.status());
        }
    }
}
