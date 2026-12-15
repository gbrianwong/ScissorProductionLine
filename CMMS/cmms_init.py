from datetime import datetime, timedelta
from cmms_database import CMmsDatabase


def initialize_cmms():
    db = CMmsDatabase()

    parts_data = [
        {"name": 'Rubber Molding Press', "description": 'Injection press that moulds the rubber grips',
         "location": 'Grip Molding Cell', "part_number": 'RM-PRESS-001'},
        {"name": 'Furnace Heating Element', "description": 'Electric heating element of the blade-hardening furnace',
         "location": 'Heat Treatment - Hardening Furnace', "part_number": 'HT-HEAT-001'},
        {"name": 'Quench Oil Pump', "description": 'Circulates quench oil for uniform blade hardening',
         "location": 'Heat Treatment - Quench Tank', "part_number": 'HT-PUMP-001'},
        {"name": 'Quench Oil Filter', "description": 'Removes scale and sludge from the quench oil',
         "location": 'Heat Treatment - Quench Tank Return Line', "part_number": 'HT-FILT-001'},
    ]

    instructions_data = {
        'Rubber Molding Press': [
            'Stop the press and lock out hydraulic and electrical power',
            'Let the heated platens and mould cool to a safe handling temperature',
            'Relieve hydraulic pressure and check the hydraulic oil level',
            'Inspect the mould cavities and vents, clean off rubber residue',
            'Check the platen and mould heaters and the thermocouples',
            'Grease the guide pillars and check the clamping unit for wear',
            'Restore power, heat up and run a test shot',
            'Check the test grip for tears, flash and air bubbles',
        ],
        'Furnace Heating Element': [
            'Lock out and tag out the furnace power supply',
            'Let the furnace cool to a safe handling temperature (check the manual; this takes hours)',
            'Verify zero voltage at the element terminals',
            'Disconnect the power leads and remove the thermocouple',
            'Remove the old element, taking care not to damage the refractory lining',
            "Install the new element and tighten terminals to the manufacturer's torque",
            'Refit the thermocouple and covers',
            'Restore power and run a low-temperature dry-out if required',
            'Verify the temperature readout against a calibrated reference',
        ],
        'Quench Oil Pump': [
            'Stop quenching and lock out the pump power',
            'Let the quench oil cool to a safe handling temperature',
            'Close the inlet and outlet valves',
            'Drain the pump into a suitable container',
            'Disconnect the piping and unbolt the pump',
            'Install the new pump and reconnect the piping',
            'Open the valves and check for leaks',
            'Restore power and confirm flow and rotation direction',
        ],
        'Quench Oil Filter': [
            'Stop the circulation pump and lock it out',
            'Let the oil cool and close the filter isolation valves',
            'Relieve pressure and drain the filter housing',
            'Remove the old cartridge and clean the housing',
            'Install the new cartridge and seal in the flow direction',
            'Close the housing, open the valves and check for leaks',
            'Run the pump and check the pressure drop',
        ],
    }

    print("Initializing CMMS Database...")
    print("-" * 60)

    for part in parts_data:
        part_id = db.add_part(
            name=part["name"],
            description=part["description"],
            location=part["location"],
            part_number=part["part_number"]
        )

        if part_id:
            print(f"[+] Added part: {part['name']} (ID: {part_id})")

            last_changed = (datetime.now() - timedelta(days=45)).date().isoformat()
            db.update_maintenance_record(
                part_id=part_id,
                last_changed=last_changed,
                change_frequency_days=90,
                performed_by="Initial Setup",
                notes="Initial installation and configuration"
            )

            if part["name"] in instructions_data:
                for step_num, instruction in enumerate(instructions_data[part["name"]], 1):
                    db.add_instruction(part_id, instruction, step_num)
                print(f"    [+] Added {len(instructions_data[part['name']])} maintenance instructions")

    print("\n" + "="*60)
    print("[+] CMMS Database initialized successfully!")
    print("="*60)
    print("\nDefault Maintenance Schedule:")
    print("  * All parts: 90-day maintenance cycle")
    print("  * Check 'cmms.db' for the database file")
    print("\nRun 'python cmms_main.py' to start the CMMS application")

    db.close()


if __name__ == "__main__":
    initialize_cmms()
