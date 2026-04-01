import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from monitoring.models import Building, Sensor, EnergyReading, AnomalyRecord, Alert


class Command(BaseCommand):
    help = 'Seed SmartGuard IoT with demo data (Updated Version)'

    def handle(self, *args, **kwargs):

        # Updated Buildings (More realistic + varied locations)
        buildings_data = [
            {
                'name': 'Azure Heights Condominium',
                'building_type': 'residential',
                'address': '88 Skyline Drive, Uptown District, Cagayan de Oro City',
                'owner_name': 'Maria Santos',
                'contact_email': '[email protected]',
            },
            {
                'name': 'Greenfield Science Academy',
                'building_type': 'school',
                'address': '15 Learning Lane, Pueblo de Oro, Cagayan de Oro City',
                'owner_name': 'Dr. Roberto Villanueva',
                'contact_email': '[email protected]',
            },
            {
                'name': 'Northpoint Business Plaza',
                'building_type': 'commercial',
                'address': '101 Trade Center Avenue, Lapasan, Cagayan de Oro City',
                'owner_name': 'Northpoint Holdings Inc.',
                'contact_email': '[email protected]',
            },
        ]

        buildings = []
        for bd in buildings_data:
            b, created = Building.objects.get_or_create(
                name=bd['name'], defaults=bd
            )
            buildings.append(b)
            self.stdout.write(
                f"  {'Created' if created else 'Exists'}: {b.name}"
            )

        # Different sensor templates per building type
        sensor_map = {
            'residential': [
                ('Main Distribution Panel', 'multi', 'HVAC System', 'Electrical Room'),
                ('Kitchen Energy Monitor', 'current', 'Induction Stove', 'Kitchen'),
            ],
            'school': [
                ('Laboratory Power Meter', 'multi', 'Computer Lab', 'IT Room'),
                ('Cafeteria Load Sensor', 'current', 'Industrial Freezer', 'Cafeteria'),
            ],
            'commercial': [
                ('Elevator Power Analyzer', 'multi', 'Elevator System', 'Service Core'),
                ('Retail Floor Monitor', 'current', 'Lighting System', 'Ground Floor'),
            ],
        }

        all_sensors = []
        for building in buildings:
            for name, stype, appliance, loc in sensor_map[building.building_type]:
                s, _ = Sensor.objects.get_or_create(
                    building=building,
                    name=name,
                    defaults={
                        'sensor_type': stype,
                        'appliance_name': appliance,
                        'location_in_building': loc,
                    }
                )
                all_sensors.append(s)

        # 120 Energy Readings per Sensor (more dynamic patterns)
        now = timezone.now()

        for sensor in all_sensors:
            if sensor.readings.count() >= 120:
                continue

            readings = []

            for i in range(120):
                ts = now - timedelta(minutes=i * 30)

                # Simulate daily usage wave pattern
                hour = ts.hour
                peak_multiplier = 1.8 if 9 <= hour <= 18 else 0.7

                base_power = random.uniform(1500, 3500) * peak_multiplier

                # 8% chance of spike
                if random.random() < 0.08:
                    power = base_power * random.uniform(2.5, 4)
                    pf = random.uniform(0.5, 0.7)
                else:
                    power = base_power
                    pf = random.uniform(0.85, 0.99)

                readings.append(EnergyReading(
                    sensor=sensor,
                    timestamp=ts,
                    current_amperes=round(power / 230, 2),
                    voltage_volts=round(random.uniform(220, 235), 2),
                    power_watts=round(power, 2),
                    power_factor=round(pf, 3),
                    energy_kwh=round(power / 1000 * 0.5, 3),  # 30-min interval
                ))

            EnergyReading.objects.bulk_create(readings)
            self.stdout.write(f"  120 readings -> {sensor.name}")

        # 12 Anomaly Records (More meaningful distribution)
        anomaly_types = ['spike', 'overload', 'pf_degradation', 'abnormal_pattern']
        severities = ['low', 'medium', 'high', 'critical']

        for i in range(12):
            sensor = random.choice(all_sensors)
            reading = sensor.readings.order_by('?').first()

            anomaly_type = random.choice(anomaly_types)

            if anomaly_type == 'overload':
                severity = random.choice(['high', 'critical'])
            elif anomaly_type == 'pf_degradation':
                severity = random.choice(['medium', 'high'])
            else:
                severity = random.choice(severities)

            anomaly = AnomalyRecord.objects.create(
                sensor=sensor,
                reading=reading,
                anomaly_type=anomaly_type,
                severity=severity,
                description=f"AI-detected {anomaly_type.replace('_', ' ')} pattern via Isolation Forest model.",
                alert_sent=random.choice([True, False]),
                resolved=random.choice([True, False]),
            )

            Alert.objects.create(
                anomaly=anomaly,
                channel=random.choice(['email', 'sms', 'push']),
            )

        self.stdout.write(self.style.SUCCESS('\nUpdated seed data created successfully!'))