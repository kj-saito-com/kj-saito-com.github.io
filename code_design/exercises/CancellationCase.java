public class CancellationCase {
    enum Status { PENDING, APPROVED, RETURNED, CANCELLED }
    record Request(long id, Status status, boolean ordered) {}

    static Request onPurchase(Request request) {
        return new Request(request.id(), request.status(), true);
    }

    static boolean showCancelButton(Request request) {
        return request.status() == Status.PENDING;
    }

    static Request cancel(Request latest) {
        if (latest.status() != Status.PENDING) {
            throw new IllegalStateException("この申請は取り消せません");
        }
        return new Request(latest.id(), Status.CANCELLED, latest.ordered());
    }

    public static void main(String[] args) {
        var atDisplay = new Request(42, Status.APPROVED, false);
        var afterPurchase = onPurchase(atDisplay);
        System.out.println("表示時: " + atDisplay);
        System.out.println("発注後: " + afterPurchase);
    }
}
