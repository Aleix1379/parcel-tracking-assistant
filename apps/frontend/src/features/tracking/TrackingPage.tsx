import { useEffect, useState } from 'react';
import './TrackingPage.css';

interface TrackingEvent {
  occurredAt: string;
  description: string;
}

interface Shipment {
  id: string;
  name: string;
  carrier: string;
  trackingNumber: string;
  status: 'in_transit' | 'delivered' | 'failed_delivery_attempt';
  lastCheckedAt: string;
  estimatedDeliveryAt: string | null;
  deliveredAt: string | null;
  events: TrackingEvent[];
}

export default function TrackingPage() {
  const [shipments, setShipments] = useState<Shipment[]>([]);

  useEffect(() => {
    setShipments([
      {
        id: 'shipment-1',
        name: 'Kitchen table',
        carrier: 'GoParcel',
        trackingNumber: 'RM-00456',
        status: 'in_transit',
        lastCheckedAt: '2026-12-14T11:25:00+01:00',
        estimatedDeliveryAt: '2026-12-14T14:00:00+01:00',
        deliveredAt: null,
        events: [
          {
            occurredAt: '2026-12-12T09:00:00+01:00',
            description: 'Package collected',
          },
          {
            occurredAt: '2026-12-13T18:30:00+01:00',
            description: 'Arrived at local depot',
          },
          {
            occurredAt: '2026-12-14T08:00:00+01:00',
            description: 'In transit',
          },
          {
            occurredAt: '2026-12-14T11:00:00+01:00',
            description: 'Out for delivery',
          },
        ],
      },
      {
        id: 'shipment-2',
        name: 'Desk lamp',
        carrier: 'BrightPost',
        trackingNumber: 'BP-00789',
        status: 'delivered',
        lastCheckedAt: '2026-12-14T11:25:00+01:00',
        estimatedDeliveryAt: '2026-12-14T10:00:00+01:00',
        deliveredAt: '2026-12-14T09:40:00+01:00',
        events: [
          {
            occurredAt: '2026-12-12T14:00:00+01:00',
            description: 'Package collected',
          },
          {
            occurredAt: '2026-12-13T19:00:00+01:00',
            description: 'Arrived at local depot',
          },
          {
            occurredAt: '2026-12-14T08:00:00+01:00',
            description: 'Out for delivery',
          },
          { occurredAt: '2026-12-14T09:40:00+01:00', description: 'Delivered' },
        ],
      },
      {
        id: 'shipment-3',
        name: 'Mechanical keyboard',
        carrier: 'SwiftParcel',
        trackingNumber: 'SP-000123',
        status: 'failed_delivery_attempt',
        lastCheckedAt: '2026-12-14T10:15:00+01:00',
        estimatedDeliveryAt: null,
        deliveredAt: null,
        events: [
          {
            occurredAt: '2026-12-12T09:00:00+01:00',
            description: 'Package collected',
          },
          {
            occurredAt: '2026-12-13T18:30:00+01:00',
            description: 'Arrived at local depot',
          },
          {
            occurredAt: '2026-12-14T08:00:00+01:00',
            description: 'Out for delivery',
          },
          {
            occurredAt: '2026-12-14T10:00:00+01:00',
            description: 'Delivery attempt failed: recipient unavailable',
          },
        ],
      },
    ]);
  }, []);

  return (
    <main className="tracking-page">
      <h1>Parcel Tracking Assistant</h1>
      <p>The frontend is ready.</p>
      <p>Data:</p>
      <pre>{JSON.stringify(shipments, null, 2)}</pre>
    </main>
  );
}
