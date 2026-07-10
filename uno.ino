// Relay Pins
#define PELTIER_RELAY   2
#define OUTLET_RELAY_1  3
#define OUTLET_RELAY_2  4
#define INLET_RELAY     5

// Change these depending on your relay module
#define RELAY_ON  LOW     // Most relay modules are Active LOW
#define RELAY_OFF HIGH

void setup()
{
    pinMode(PELTIER_RELAY, OUTPUT);
    pinMode(OUTLET_RELAY_1, OUTPUT);
    pinMode(OUTLET_RELAY_2, OUTPUT);
    pinMode(INLET_RELAY, OUTPUT);

    // Initially OFF
    digitalWrite(PELTIER_RELAY, RELAY_OFF);
    digitalWrite(OUTLET_RELAY_1, RELAY_OFF);
    digitalWrite(OUTLET_RELAY_2, RELAY_OFF);
    digitalWrite(INLET_RELAY, RELAY_OFF);

    Serial.begin(9600);
}

void loop()
{
    Serial.println("System ON");

    // Turn everything ON
    digitalWrite(PELTIER_RELAY, RELAY_ON);

    digitalWrite(OUTLET_RELAY_1, RELAY_ON);
    digitalWrite(OUTLET_RELAY_2, RELAY_ON);

    digitalWrite(INLET_RELAY, RELAY_ON);

    delay(30000);

    Serial.println("System OFF");

    // Turn everything OFF
    digitalWrite(PELTIER_RELAY, RELAY_OFF);

    digitalWrite(OUTLET_RELAY_1, RELAY_OFF);
    digitalWrite(OUTLET_RELAY_2, RELAY_OFF);

    digitalWrite(INLET_RELAY, RELAY_OFF);

    delay(10000);
}


//------------------------------------------------------------------------------
void peltierOn()
{
    digitalWrite(PELTIER_RELAY, RELAY_ON);
}

void peltierOff()
{
    digitalWrite(PELTIER_RELAY, RELAY_OFF);
}

void outletFansOn()
{
    digitalWrite(OUTLET_RELAY_1, RELAY_ON);
    digitalWrite(OUTLET_RELAY_2, RELAY_ON);
}

void outletFansOff()
{
    digitalWrite(OUTLET_RELAY_1, RELAY_OFF);
    digitalWrite(OUTLET_RELAY_2, RELAY_OFF);
}

void inletFansOn()
{
    digitalWrite(INLET_RELAY, RELAY_ON);
}

void inletFansOff()
{
    digitalWrite(INLET_RELAY, RELAY_OFF);
}
//-----------------------------------------------------------------------------------
peltierOn();
outletFansOn();
inletFansOn();
//-----------------------------------------------------------------------------------
peltierOff();
outletFansOff();
inletFansOff();