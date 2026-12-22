V-19 Nautilus | Tern powered flight test
0.9.9 Roll derivative for Nuclear Option 0.35 Windows Mono, build 4ef2cea3b2d3
Requires BepInEx 5.4.23.4 and Blueprinter 2.2.0. Offline lab only.

Setup
Close the isolated player. Keep its earlier Nautilus files backed up outside
plugins. Extract BepInEx from this archive into that isolated copy. Load only
one Nautilus.dll and one Nautilus_0.9.3.nobp. The art bundle is unchanged.
The Tern meshes are embedded in the DLL. The model file is optional.
Restore the prior pair to roll back. No probe or test commands are required.

Flying the Tern
Choose Mixed (one scout, two SAMs) or Scout pair at the dorsal station.
Maritime picket retains six SAMs. The empty option and wings are independent.
With the bay above water and the aircraft upright, press Alt+1 for the port
scout or Alt+2 for starboard. Press again in Patrol to recall that scout.
Keep the bay clear of water. Keep bank and pitch gentle and speed below
215 m/s during launch and recovery. Leave a clear path ahead and above.
LEVEL or SLOW means the bay is outside the launch or docking envelope.
Retract landing gear for SAM launch.

The scissor lift raises a folded Tern past the hatch. Wings and fins open
on the cradle. The scout lifts off at the speed of the moving deck. It uses
four vectoring jets until the wings take the load, then accelerates into
patrol. Allow about 15 seconds from a floating start. A second scout may
queue for the deck. Press its key again while queued to cancel.

The lower-left display shows state, fuel percentage, rounds and tracks.
TERN 01 and TERN 02 use a gull-wing marker on the HUD and map. Capture
means the aircraft is braking or waiting for clearance. In Final it matches
the deck and settles on the raised cradle. Dock begins after latching.
Keep the aircraft steady through the descent. A second scout waits clear.
DMG indicates damage. A badly damaged scout attempts to return. Lost
means that aircraft is gone. Service restores the scout over at least eight
seconds. It stays inside until commanded. SAMs are serviced separately.

Implementation limits
The powered launch uses a custom flight model. The native aircraft, damage
components and map marker start at the handoff to the patrol pilot and stay
active through approach until latch. The standard UCAV1 AI flies patrol.
A Tern-specific controller takes over thrust and attitude during recovery.
It uses the game's merged rigidbody with native aerodynamic dimensions.
The 22 kg carried allowance, small collision shapes and lift jets are
gameplay approximations. The 1200 gauge is normalized fuel, not measured
endurance. Use in offline tests only. Combat retrieval, real pilot input
and multiplayer are unqualified.
