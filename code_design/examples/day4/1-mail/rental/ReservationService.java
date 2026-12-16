package rental;

import java.util.Map;

/** 予約の確定・取消。延長は、この回では変わらないので置いていない。 */
public class ReservationService {
    // 支払い方法と、その処理をする部品の対応
    private final Map<PaymentMethod, Payment> payments;
    // 部屋の空き枠
    private final RoomSlots slots;
    // 予約の保存先
    private final ReservationRepository reservations;
    // メールを送る部品
    private final Mailer mailer;

    public ReservationService(
            Map<PaymentMethod, Payment> payments,
            RoomSlots slots,
            ReservationRepository reservations,
            Mailer mailer) {
        this.payments = payments;
        this.slots = slots;
        this.reservations = reservations;
        this.mailer = mailer;
    }

    // 仮予約を確定する
    public void confirm(Reservation r) {
        // 仮予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.TENTATIVE);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onConfirm(r);
        // 成功したら、予約を確定にする
        r.setStatus(ReservationStatus.CONFIRMED);
        // 予約を保存する
        reservations.save(r);
        // 確定：確定のメールを送る
        mailer.sendConfirmed(r);
    }

    // 確定した予約を、利用の前に取り消す
    public void cancel(Reservation r, int cancelFee) {
        // 確定した予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.CONFIRMED);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onCancel(r, cancelFee);
        // 成功したら、予約を取消にして、枠を空ける
        r.setStatus(ReservationStatus.CANCELLED);
        slots.release(r);
        // 予約を保存する
        reservations.save(r);
        // 取消：取消のメールを送る
        mailer.sendCancelled(r);
    }

    private static void requireStatus(Reservation r, ReservationStatus expected) {
        if (r.status() != expected) {
            throw new IllegalStateException("この操作ができる状態ではありません：" + r.status());
        }
    }
}
