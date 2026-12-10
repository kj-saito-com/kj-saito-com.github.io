import java.util.function.LongConsumer;
import java.util.function.LongSupplier;

final class PatternExamples {
    abstract static class ReviewSheet {
        final String print(PurchasePorts.PurchaseOrder order) {
            return "申請 " + order.requestId() + " / " + approver(order);
        }

        abstract String approver(PurchasePorts.PurchaseOrder order);
    }

    static final class LabReviewSheet extends ReviewSheet {
        String approver(PurchasePorts.PurchaseOrder order) {
            return order.amountYen() >= 30_000 ? "研究責任者" : "課長";
        }
    }

    abstract static class PurchaseJob {
        final PurchasePorts.Receipt run(PurchasePorts.PurchaseOrder order) {
            return createGateway().send(order);
        }

        abstract PurchasePorts.Gateway createGateway();
    }

    static final class LegacyJob extends PurchaseJob {
        PurchasePorts.Gateway createGateway() {
            return new PurchasePorts.LegacyAdapter(new PurchasePorts.LegacyApi());
        }
    }

    record DetailedOrder(long requestId, int amountYen, String note, String deliveryMemo) {
        static class Builder {
            private final long requestId;
            private final int amountYen;
            private String note = "";
            private String deliveryMemo = "";

            Builder(long requestId, int amountYen) {
                this.requestId = requestId;
                this.amountYen = amountYen;
            }

            Builder note(String note) {
                this.note = note;
                return this;
            }

            Builder deliveryMemo(String deliveryMemo) {
                this.deliveryMemo = deliveryMemo;
                return this;
            }

            DetailedOrder build() {
                return new DetailedOrder(requestId, amountYen, note, deliveryMemo);
            }
        }
    }

    record TimedGateway(PurchasePorts.Gateway delegate, LongSupplier clock, LongConsumer recordTime)
            implements PurchasePorts.Gateway {
        public PurchasePorts.Receipt send(PurchasePorts.PurchaseOrder order) {
            long start = clock.getAsLong();
            try {
                return delegate.send(order);
            } finally {
                recordTime.accept(clock.getAsLong() - start);
            }
        }
    }

    interface ProcurementSystem {
        void validate(PurchasePorts.PurchaseOrder order);
        PurchasePorts.Receipt register(PurchasePorts.PurchaseOrder order);
    }

    record ProcurementFacade(ProcurementSystem system) {
        PurchasePorts.Receipt request(PurchasePorts.PurchaseOrder order) {
            system.validate(order);
            return system.register(order);
        }
    }
}
