from django.db import models
from django.utils import timezone


class Building(models.Model):
    BUILDING_TYPES = [
        ('residential', 'Residential'),
        ('school',      'School'),
        ('commercial',  'Commercial'),
        ('government',  'Government'),
    ]
    name           = models.CharField(max_length=200)
    building_type  = models.CharField(max_length=20, choices=BUILDING_TYPES)
    address        = models.TextField()
    owner_name     = models.CharField(max_length=100)
    contact_email  = models.EmailField()
    created_at     = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.building_type})"


class Sensor(models.Model):
    SENSOR_TYPES = [
        ('current', 'Current Sensor'),
        ('voltage', 'Voltage Sensor'),
        ('power',   'Power Meter'),
        ('multi',   'Multi-Parameter'),
    ]
    building             = models.ForeignKey(
        Building, on_delete=models.CASCADE, related_name='sensors'
    )
    name                 = models.CharField(max_length=100)
    sensor_type          = models.CharField(max_length=20, choices=SENSOR_TYPES)
    appliance_name       = models.CharField(max_length=100)
    location_in_building = models.CharField(max_length=100)
    installed_at         = models.DateTimeField(auto_now_add=True)
    is_active            = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.building.name}"


class EnergyReading(models.Model):
    sensor          = models.ForeignKey(
        Sensor, on_delete=models.CASCADE, related_name='readings'
    )
    timestamp       = models.DateTimeField(default=timezone.now)
    current_amperes = models.FloatField()
    voltage_volts   = models.FloatField()
    power_watts     = models.FloatField()
    power_factor    = models.FloatField(
        help_text="0.0 to 1.0. Below 0.85 is concerning."
    )
    energy_kwh      = models.FloatField(help_text="Cumulative kWh reading")

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Reading @ {self.timestamp} | {self.power_watts}W"


class AnomalyRecord(models.Model):
    ANOMALY_TYPES = [
        ('spike',            'Energy Spike'),
        ('overload',         'Electrical Overload'),
        ('pf_degradation',   'Power Factor Degradation'),
        ('abnormal_pattern', 'Abnormal Consumption Pattern'),
    ]
    SEVERITY = [
        ('low',      'Low'),
        ('medium',   'Medium'),
        ('high',     'High'),
        ('critical', 'Critical'),
    ]
    sensor       = models.ForeignKey(
        Sensor, on_delete=models.CASCADE, related_name='anomalies'
    )
    reading      = models.ForeignKey(
        EnergyReading, on_delete=models.SET_NULL, null=True, blank=True
    )
    anomaly_type = models.CharField(max_length=30, choices=ANOMALY_TYPES)
    severity     = models.CharField(max_length=10, choices=SEVERITY)
    detected_at  = models.DateTimeField(auto_now_add=True)
    description  = models.TextField()
    alert_sent   = models.BooleanField(default=False)
    resolved     = models.BooleanField(default=False)
    resolved_at  = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.anomaly_type} | {self.severity} @ {self.detected_at}"


class Alert(models.Model):
    CHANNELS = [
        ('email', 'Email'),
        ('sms',   'SMS'),
        ('push',  'Push Notification'),
    ]
    anomaly         = models.ForeignKey(
        AnomalyRecord, on_delete=models.CASCADE, related_name='alerts'
    )
    sent_at         = models.DateTimeField(auto_now_add=True)
    channel         = models.CharField(max_length=20, choices=CHANNELS)
    acknowledged    = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Alert via {self.channel} @ {self.sent_at}"