//! Remote functions for tools/workbench.py. Only compiled in Workbench, never part of the game.
class Andx_TrailersToolRequest : JsonApiStruct
{
	string Cmd;
	string Arg;

	void Andx_TrailersToolRequest()
	{
		RegV("Cmd");
		RegV("Arg");
	}
}

class Andx_TrailersToolResponse : JsonApiStruct
{
	string Result;

	void Andx_TrailersToolResponse()
	{
		RegV("Result");
	}
}

class Andx_TrailersTool : NetApiHandler
{
	override JsonApiStruct GetRequest()
	{
		return new Andx_TrailersToolRequest();
	}

	override JsonApiStruct GetResponse(JsonApiStruct request)
	{
		Andx_TrailersToolRequest req = Andx_TrailersToolRequest.Cast(request);
		Andx_TrailersToolResponse response = new Andx_TrailersToolResponse();
		response.Result = Run(req.Cmd, req.Arg);
		return response;
	}

	protected string Run(string cmd, string arg)
	{
		if (cmd == "register")
		{
			ResourceManager rm = Workbench.GetModule(ResourceManager);
			if (!rm)
				return "no resource manager";
			if (rm.RegisterResourceFile(arg, true))
				return "ok";
			return "failed";
		}
		if (cmd == "rebuild")
		{
			ResourceManager rm = Workbench.GetModule(ResourceManager);
			if (!rm)
				return "no resource manager";
			array<string> files = {};
			arg.Split("|", files, true);
			rm.RebuildResourceFiles(files, "PC");
			return "ok";
		}
		if (cmd == "find")
			return Find(arg);
		if (cmd == "cat")
			return Cat(arg);
		if (cmd == "size")
			return TextureSize(arg);
		if (cmd == "gm")
			return GameMaster(arg);
		if (cmd == "open")
		{
			Workbench.OpenModule(WorldEditor);
			WorldEditor editor = Workbench.GetModule(WorldEditor);
			return editor.SetOpenedResource(arg).ToString();
		}
		if (cmd == "play" || cmd == "stop")
		{
			// leave nothing running or alive while the editor closes the game world
			if (GetGame() && GetGame().GetCallqueue())
			{
				GetGame().GetCallqueue().Remove(DriveStep);
				GetGame().GetCallqueue().Remove(CameraStep);
			}
			if (s_Vehicle)
				SCR_EntityHelper.DeleteEntityAndChildren(s_Vehicle);
			s_Vehicle = null;
			s_User = null;
			s_bDriving = false;
			s_aCamera = null;
			WorldEditor editor = Workbench.GetModule(WorldEditor);
			if (cmd == "play")
				editor.SwitchToGameMode();
			else
				editor.SwitchToEditMode();
			return "ok";
		}
		if (cmd == "spawn")
			return Spawn(arg);
		if (cmd == "clear") // everything this tool has spawned, or the next vehicle ends up inside an old one
		{
			foreach (IEntity old : s_aSpawned)
			{
				if (old)
					SCR_EntityHelper.DeleteEntityAndChildren(old);
			}
			s_aSpawned.Clear();
			s_Vehicle = null;
			s_User = null;
			s_bDriving = false;
			GetGame().GetCallqueue().Remove(DriveStep);
			return "ok";
		}
		if (cmd == "place")
			return Place(arg);
		if (cmd == "key")
			return Key(arg);
		if (cmd == "canvas") // 0 down, 1 up, 2 closed all round
			return Setting(Andx_TrailersCanvasEditorAttribute, arg);
		if (cmd == "camouflage")
			return Setting(Andx_TrailersCamouflageEditorAttribute, arg);
		if (cmd == "boards")
			return Setting(Andx_TrailersWarningBoardsEditorAttribute, arg);
		if (cmd == "pick")
			return Pick(arg);
		if (cmd == "fuel")
			return Fuel(arg);
		if (cmd == "generator") // 1 or 0 starts or stops it
		{
			Andx_TrailersGeneratorComponent generator = Andx_TrailersGeneratorComponent.Get(s_Vehicle);
			if (!generator)
				return "no generator";
			if (!arg.IsEmpty())
				generator.SetRunning(arg == "1");
			return "running " + generator.IsRunning() + " sound " + generator.IsSoundPlaying() + " fuel " + generator.GetFuel();
		}
		if (cmd == "rest") // mm/s and mrad/s: the game lets nobody spawn at a vehicle that is not exactly at rest
		{
			Physics physics = s_Vehicle.GetPhysics();
			VehicleWheeledSimulation wheels = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
			if (arg == "park") // as after the driver has got out
			{
				s_bDriving = false;
				GetGame().GetCallqueue().Remove(DriveStep);
				wheels.EngineStop();
				wheels.SetThrottle(0);
				wheels.SetBreak(1, true);
				physics.SetActive(ActiveState.ACTIVE);
				CarControllerComponent car = CarControllerComponent.Cast(s_Vehicle.FindComponent(CarControllerComponent));
				if (car)
					car.SetPersistentHandBrake(true);
			}
			if (arg == "sleep")
			{
				physics.SetVelocity(vector.Zero);
				physics.SetAngularVelocity(vector.Zero);
				physics.SetActive(ActiveState.INACTIVE);
			}
			return string.Format("%1 %2 active %3", physics.GetVelocity().Length() * 1000, physics.GetAngularVelocity().Length() * 1000, physics.IsActive());
		}
		if (cmd == "spawnpoints")
			return SpawnPoints(arg);
		if (cmd == "supplies")
			return Supplies(arg);
		if (cmd == "report")
			return Report();
		if (cmd == "road")
			return NearestRoad(arg);
		if (cmd == "drive")
			return Drive(arg);
		if (cmd == "signal")
			return Signal(arg);
		if (cmd == "fill")
			return Fill();
		if (cmd == "soldier") // prefab of the next ones for "crew" and "user"
		{
			s_sSoldier = arg;
			return arg;
		}
		if (cmd == "crew")
			return Crew(arg);
		if (cmd == "user")
			return User(arg);
		if (cmd == "seat")
			return Seat(arg);
		if (cmd == "lights")
			return Lights(arg);
		if (cmd == "covers")
			return Setting(Andx_CoreWindowCoversEditorAttribute, arg);
		if (cmd == "tape")
			return Setting(Andx_CorePlateTapeEditorAttribute, arg);
		if (cmd == "mark")
			return Mark(arg);
		if (cmd == "health")
			return Health(arg);
		if (cmd == "look")
			return Look();
		if (cmd == "time")
		{
			ChimeraWorld world = ChimeraWorld.CastFrom(GetGame().GetWorld());
			TimeAndWeatherManagerEntity manager = world.GetTimeAndWeatherManager();
			if (!manager)
				return "no weather manager in this world";
			manager.SetTimeOfTheDay(arg.ToFloat(), true);
			return "time " + manager.GetTimeOfTheDay();
		}
		if (cmd == "weather")
		{
			// "Clear", "Cloudy", "Overcast", "Rainy": the same light for every picture
			ChimeraWorld weatherWorld = ChimeraWorld.CastFrom(GetGame().GetWorld());
			TimeAndWeatherManagerEntity weather = weatherWorld.GetTimeAndWeatherManager();
			if (!weather)
				return "no weather manager in this world";
			weather.ForceWeatherTo(true, arg);
			return "weather " + weather.GetCurrentWeatherState().GetStateName();
		}
		if (cmd == "speed")
		{
			// forward speed in km/h, to check the top speed in a small world
			if (!s_Vehicle)
				return "spawn first";
			s_Vehicle.GetPhysics().SetVelocity(s_Vehicle.VectorToParent(Vector(0, 0, arg.ToFloat() / 3.6)));
			return "ok";
		}
		if (cmd == "me")
			return Me();
		if (cmd == "thermal")
		{
			// material of the thermal effect for the current camera, or nothing to switch it off
			BaseWorld thermalWorld = GetGame().GetWorld();
			thermalWorld.SetCameraPostProcessEffect(thermalWorld.GetCurrentCameraId(), 11, PostProcessEffectType.ThermalImaging, arg);
			return "ok";
		}
		if (cmd == "dampening")
		{
			// how much the seat of the player muffles sounds from outside
			const string variables = "{A60F08955792B575}Sounds/_SharedData/Variables/GlobalVariables.conf";
			return "coverage " + AudioSystem.GetVariableValue("GCurrVehicleCoverage", variables) + " interior " + AudioSystem.GetVariableValue("GVehicleInterior", variables);
		}
		if (cmd == "bones")
			return Bones(arg);
		if (cmd == "gun")
			return Gun(arg);
		if (cmd == "input")
			return Input(arg);
		if (cmd == "kit")
			return Kit();
		if (cmd == "detach")
			return Detach(arg);
		if (cmd == "parts")
			return Parts(s_Vehicle, arg);
		if (cmd == "actions")
			return Actions(-1);
		if (cmd == "act")
			return Actions(arg.ToInt());
		if (cmd == "walk")
			return Walk(arg);
		if (cmd == "trace")
			return Trace(arg);
		if (cmd == "fps")
			return System.GetFPS().ToString();
		if (cmd == "cam")
			return Camera(arg);
		if (cmd == "shot")
			return System.MakeScreenshot("$profile:" + arg).ToString();
		return "unknown command " + cmd;
	}

	protected ref array<string> m_aFound;

	//! "ext word word": resources with this extension whose path contains every word
	protected string Find(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		SearchResourcesFilter filter = new SearchResourcesFilter();
		filter.fileExtensions = {words[0]};
		words.RemoveOrdered(0);
		filter.searchStr = words;
		m_aFound = {};
		ResourceDatabase.SearchResources(filter, OnFound);
		string text;
		foreach (string path : m_aFound)
			text += path + "\n";
		return text;
	}

	protected void OnFound(ResourceName name, string exactPath = "")
	{
		m_aFound.Insert(name);
	}

	//! Copies a text resource of the game into the profile folder, so that it can be read outside
	protected string Cat(string path)
	{
		FileHandle source = FileIO.OpenFile(path, FileMode.READ);
		if (!source)
			return "cannot open";
		FileHandle target = FileIO.OpenFile("$profile:cat.txt", FileMode.WRITE);
		string line;
		int count;
		while (source.ReadLine(line) >= 0)
		{
			target.WriteLine(line);
			count++;
		}
		source.Close();
		target.Close();
		return count.ToString() + " lines";
	}

	//! Width and height from the header of a texture (.edds)
	protected string TextureSize(string path)
	{
		FileHandle file = FileIO.OpenFile(path, FileMode.READ);
		if (!file)
			return "cannot open";
		int value, width, height;
		file.Read(value, 4);
		file.Read(value, 4);
		file.Read(value, 4);
		file.Read(height, 4);
		file.Read(width, 4);
		file.Close();
		return width.ToString() + " x " + height.ToString();
	}

	//! Changes a value through the Game Master's own setting (its editor must be open), without arguments: state
	protected string Setting(typename type, string arg)
	{
		SCR_AttributesManagerEditorComponentClass data = SCR_AttributesManagerEditorComponentClass.Cast(SCR_AttributesManagerEditorComponentClass.GetInstance(SCR_AttributesManagerEditorComponent, true));
		if (!data || !s_Vehicle)
			return "no settings or no vehicle";
		SCR_AttributesManagerEditorComponent manager = SCR_AttributesManagerEditorComponent.Cast(SCR_AttributesManagerEditorComponent.GetInstance(SCR_AttributesManagerEditorComponent, true));
		SCR_EditableEntityComponent item = SCR_EditableEntityComponent.GetEditableEntity(s_Vehicle);
		for (int i = 0, count = data.GetAttributesCount(); i < count; i++)
		{
			SCR_BaseEditorAttribute attribute = data.GetAttribute(i);
			if (!attribute || attribute.Type() != type)
				continue;
			if (!attribute.ReadVariable(item, manager))
				continue; // the same kind for another version of the vehicle
			if (arg != "")
				attribute.WriteVariable(item, SCR_BaseEditorAttributeVar.CreateInt(arg.ToInt()), manager, 0);
			SCR_BaseEditorAttributeVar state = attribute.ReadVariable(item, manager);
			return "setting " + i + " of " + count + ", value " + state.GetInt();
		}
		return "not offered here, " + data.GetAttributesCount() + " settings";
	}

	//! "close" closes the Game Master; other text opens it and lists the vehicles it offers whose path contains the text
	protected string GameMaster(string part)
	{
		SCR_EditorManagerEntity manager = SCR_EditorManagerEntity.GetInstance();
		if (!manager)
			return "no editor manager";
		if (part == "close")
		{
			manager.Close();
			return "opened " + manager.IsOpened() + " camera " + GetGame().GetCameraManager().CurrentCamera();
		}
		if (!manager.IsOpened())
			manager.Open();
		SCR_PlacingEditorComponentClass data = SCR_PlacingEditorComponentClass.Cast(SCR_PlacingEditorComponentClass.GetInstance(SCR_PlacingEditorComponent, true));
		if (!data)
			return "no placing component yet";
		array<ResourceName> prefabs = {};
		data.GetPrefabs(prefabs, true);
		SCR_ContentBrowserEditorComponent browser = SCR_ContentBrowserEditorComponent.Cast(SCR_ContentBrowserEditorComponent.GetInstance(SCR_ContentBrowserEditorComponent, true));
		string text = "offers " + prefabs.Count().ToString();
		foreach (ResourceName prefab : prefabs)
		{
			if (prefab.Contains(part))
			{
				int id = data.GetPrefabID(prefab);
				text += "\n" + id.ToString() + " " + prefab;
				if (browser && browser.GetInfo(id))
				{
					SCR_EditableEntityUIInfo info = browser.GetInfo(id);
					array<EEditableEntityLabel> labels = {};
					info.GetEntityLabels(labels);
					text += " '" + info.GetName() + "' faction " + info.GetFactionKey() + " picture " + info.GetImage() + " available " + browser.IsPrefabIDAvailable(id).ToString() + " labels";
					foreach (EEditableEntityLabel label : labels)
					{
						text += " " + typename.EnumToString(EEditableEntityLabel, label);
					}
				}
				else
				{
					text += " no info";
				}
			}
		}
		if (browser && !part.IsEmpty())
		{
			// show modded vehicles in the bar at the bottom (the text search only knows names from string tables)
			browser.ResetAllLabels();
			browser.SetLabel(EEditableEntityLabel.ENTITYTYPE_VEHICLE, true);
			browser.SetLabel(EEditableEntityLabel.CONTENT_MODDED, true);
			browser.FilterEntries();
			text += "\nmodded vehicles in the menu " + browser.GetFilteredPrefabCount().ToString();
		}
		return text;
	}

	protected static IEntity s_Vehicle;

	protected static ref array<IEntity> s_aSpawned = {};

	//! "prefab x z [yaw]"
	protected string Spawn(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		BaseWorld world = GetGame().GetWorld();
		if (!world)
			return "no world";
		// a vehicle spawned into a world that still loads never starts its scripts
		// and one spawned while another thread loads freezes the Workbench: the clock runs only afterwards
		if (!GetGame().InPlayMode() || world.GetWorldTime() < 2000)
			return "not playing yet";
		Resource resource = Resource.Load(words[0]);
		if (!resource.IsValid())
			return "prefab not found";
		if (s_Vehicle && words.Count() < 5) // fifth word: keep the one before
			SCR_EntityHelper.DeleteEntityAndChildren(s_Vehicle);
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector position = Vector(words[1].ToFloat(), 0, words[2].ToFloat());
		position[1] = world.GetSurfaceY(position[0], position[2]) + 0.3;
		if (words.Count() > 3)
			Math3D.AnglesToMatrix(Vector(words[3].ToFloat(), 0, 0), params.Transform);
		params.Transform[3] = position;
		s_Vehicle = GetGame().SpawnEntityPrefab(resource, world, params);
		s_aSpawned.Insert(s_Vehicle);
		if (!s_Vehicle)
			return "not spawned";
		HideArea(s_Vehicle);
		return "spawned at " + position.ToString();
	}

	//! The Game Master shows the range of a support station as a white wall, which spoils every picture
	protected static bool HideArea(IEntity entity)
	{
		if (entity.FindComponent(SCR_SupportStationAreaMeshComponent))
		{
			SCR_EntityHelper.DeleteEntityAndChildren(entity);
			return true;
		}
		IEntity child = entity.GetChildren();
		while (child)
		{
			IEntity next = child.GetSibling();
			if (HideArea(child))
				return true;
			child = next;
		}
		return false;
	}

	//! Store of every vehicle standing here, with its stacks; a number sets that of the current one, "on" switches supplies on in the game mode
	protected string Supplies(string arg)
	{
		string text;
		SCR_BaseGameMode mode = SCR_BaseGameMode.Cast(GetGame().GetGameMode());
		if (mode && arg == "on")
		{
			mode.SetResourceTypeEnabled(true);
			arg = "";
		}
		if (mode)
			text = "supplies in this mode: " + mode.IsResourceTypeEnabled().ToString() + "\n";
		foreach (IEntity vehicle : s_aSpawned)
		{
			if (!vehicle)
				continue;
			SCR_ResourceComponent resources = SCR_ResourceComponent.Cast(vehicle.FindComponent(SCR_ResourceComponent));
			SlotManagerComponent slots = SlotManagerComponent.Cast(vehicle.FindComponent(SlotManagerComponent));
			if (!resources && slots && slots.GetSlotByName("Body") && slots.GetSlotByName("Body").GetAttachedEntity()) // maintenance: the body has the store
				resources = SCR_ResourceComponent.Cast(slots.GetSlotByName("Body").GetAttachedEntity().FindComponent(SCR_ResourceComponent));
			if (!resources)
				continue;
			SCR_ResourceEncapsulator store = resources.GetEncapsulator(EResourceType.SUPPLIES);
			SCR_ResourceContainer own = resources.GetContainer(EResourceType.SUPPLIES);
			if (store)
			{
				if (!arg.IsEmpty() && vehicle == s_Vehicle)
				{
					float change = arg.ToFloat() - store.GetAggregatedResourceValue();
					if (change > 0)
						store.RequestGeneration(change);
					else
						store.RequestConsumtion(-change);
				}
				text += "store " + store.GetAggregatedResourceValue() + "/" + store.GetAggregatedMaxResourceValue();
			}
			else if (own && !arg.IsEmpty() && vehicle == s_Vehicle)
				own.SetResourceValue(arg.ToFloat());
			if (!store && own)
				text += "container " + own.GetResourceValue() + "/" + own.GetMaxResourceValue();
			IEntity child = vehicle.GetChildren();
			while (child)
			{
				resources = SCR_ResourceComponent.Cast(child.FindComponent(SCR_ResourceComponent));
				if (resources && resources.GetContainer(EResourceType.SUPPLIES))
				{
					text += " | " + vehicle.CoordToLocal(child.GetOrigin()).ToString() + " " + resources.GetContainer(EResourceType.SUPPLIES).GetResourceValue();
					if (child.GetFlags() & EntityFlags.VISIBLE)
						text += " visible";
				}
				child = child.GetSibling();
			}
			text += "\n";
		}
		return text;
	}

	//! "litres": sets the first tank of the vehicle. Without a number only the state
	protected string Fuel(string arg)
	{
		string text;
		if (!s_Vehicle)
			return "no vehicle";
		array<SCR_FuelManagerComponent> managers = {};
		managers.Insert(SCR_FuelManagerComponent.Cast(s_Vehicle.FindComponent(SCR_FuelManagerComponent)));
		IEntity child = s_Vehicle.GetChildren();
		while (child)
		{
			managers.Insert(SCR_FuelManagerComponent.Cast(child.FindComponent(SCR_FuelManagerComponent)));
			child = child.GetSibling();
		}
		foreach (SCR_FuelManagerComponent fuel : managers)
		{
			if (!fuel)
				continue;
			array<BaseFuelNode> nodes = {};
			fuel.GetFuelNodesList(nodes);
			foreach (BaseFuelNode node : nodes)
			{
				if (!arg.IsEmpty())
					node.SetFuel(arg.ToFloat());
				arg = "";
				text += node.GetFuel().ToString() + "/" + node.GetMaxFuel().ToString() + " ";
			}
		}
		return text;
	}

	//! Every spawn point with faction, state and place; with a word: whether the player could appear there now
	//! "1" or "0" first sets whether the Game Master allows spawning at radio vehicles: off by default there
	protected string SpawnPoints(string arg)
	{
		string text;
		SCR_PlayerSpawnPointManagerComponent manager = SCR_PlayerSpawnPointManagerComponent.Cast(GetGame().GetGameMode().FindComponent(SCR_PlayerSpawnPointManagerComponent));
		if (manager && !arg.IsEmpty())
			manager.EnableRadioVehicleSpawning(arg == "1");
		if (manager)
			text = "radio vehicles allowed " + manager.IsRadioVehicleSpawningEnabled() + "\n";
		foreach (SCR_SpawnPoint point : SCR_SpawnPoint.GetSpawnPoints())
		{
			SCR_ESpawnResult result;
			bool free = point.CanReserveFor_S(1, result);
			vector place, angles;
			point.GetPositionAndRotation(place, angles);
			IEntity parent = point.GetRootParent();
			BaseRadioComponent radio = BaseRadioComponent.Cast(parent.FindComponent(BaseRadioComponent));
			float range = -1;
			if (radio && radio.TransceiversCount() > 0)
				range = radio.GetTransceiver(0).GetRange();

			text += string.Format("'%1' faction '%2' enabled %3 free %4 %5 at %6 origin %7 radio %8\n", point.GetSpawnPointName(), point.GetFactionKey(), point.IsSpawnPointEnabled(), free, typename.EnumToString(SCR_ESpawnResult, result), place, point.GetOrigin(), range);
		}

		return text;
	}


	//! "prefab x z" while editing: a vehicle that belongs to the world, as in a mission. Never save the world afterwards.
	protected string Place(string arg)
	{
		if (GetGame().InPlayMode())
			return "stop first";
		array<string> words = {};
		arg.Split(" ", words, true);
		WorldEditor editor = Workbench.GetModule(WorldEditor);
		WorldEditorAPI api = editor.GetApi();
		if (!api || !api.GetWorld())
			return "no world";
		vector position = Vector(words[1].ToFloat(), 0, words[2].ToFloat());
		position[1] = api.GetTerrainSurfaceY(position[0], position[2]) + 0.3;
		api.BeginEntityAction("Trailers test");
		IEntitySource source = api.CreateEntity(words[0], "", api.GetCurrentEntityLayerId(), null, position, vector.Zero);
		api.EndEntityAction();
		s_Placed = source;
		return "placed " + (source != null) + " at " + position;
	}

	protected static IEntitySource s_Placed;

	//! "component attribute value" while editing: changes the vehicle placed last, as its properties in the World Editor do
	protected string Key(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		WorldEditor editor = Workbench.GetModule(WorldEditor);
		WorldEditorAPI api = editor.GetApi();
		if (!s_Placed || !api || words.Count() != 3)
			return "place a vehicle first";
		array<ref ContainerIdPathEntry> path = {new ContainerIdPathEntry(words[0])};
		api.BeginEntityAction("Trailers test");
		bool done = api.SetVariableValue(s_Placed, path, words[1], words[2]);
		api.EndEntityAction();
		string models;
		IEntity child = api.SourceToEntity(s_Placed).GetChildren();
		while (child)
		{
			if (child.GetVObject())
				models += " " + FilePath.StripPath(child.GetVObject().GetResourceName());
			child = child.GetSibling();
		}
		return "set " + done + ", models:" + models;
	}

	//! "x z" in the game: takes the vehicle that stands there for the other commands
	protected string Pick(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		BaseWorld world = GetGame().GetWorld();
		if (!world)
			return "no world";
		s_aNear = {};
		world.QueryEntitiesBySphere(Vector(words[0].ToFloat(), world.GetSurfaceY(words[0].ToFloat(), words[1].ToFloat()), words[1].ToFloat()), 15, AddVehicle);
		IEntity best;
		float nearest = 1000;
		foreach (IEntity entity : s_aNear)
		{
			vector origin = entity.GetOrigin();
			float distance = vector.DistanceXZ(origin, Vector(words[0].ToFloat(), 0, words[1].ToFloat()));
			if (!Vehicle.Cast(entity) || distance > nearest)
				continue;
			nearest = distance;
			best = entity;
		}
		if (!best)
			return "none";
		s_Vehicle = best;
		return "picked " + best.GetPrefabData().GetPrefabName();
	}

	//! "x z": the closest road with its points
	protected string NearestRoad(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		SCR_AIWorld aiWorld = SCR_AIWorld.Cast(GetGame().GetAIWorld());
		if (!aiWorld || !aiWorld.GetRoadNetworkManager())
			return "no road network";
		BaseRoad road;
		float distance;
		aiWorld.GetRoadNetworkManager().GetClosestRoad(Vector(words[0].ToFloat(), 0, words[1].ToFloat()), road, distance);
		if (!road)
			return "none";
		array<vector> points = {};
		road.GetPoints(points);
		string text = "width " + road.GetWidth() + " distance " + distance;
		foreach (vector point : points)
			text += " | " + point[0] + " " + point[1] + " " + point[2];
		return text;
	}

	protected static bool s_bAuto;
	protected static bool s_bDriving;
	protected static int s_iGear;
	protected static float s_fThrottle, s_fSteering, s_fBrake, s_fShift;

	//! "gear throttle steering brake": test driver with automatic clutch; gear "a" shifts by itself
	//! (0 reverse, 1 neutral, 2 first gear)
	protected string Drive(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 4)
			return "no vehicle or too few values";
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
		if (!simulation || !simulation.IsValid())
			return "no simulation";
		Physics physics = s_Vehicle.GetPhysics();
		if (physics)
			physics.SetActive(ActiveState.ACTIVE); // not ALWAYS_ACTIVE: it would never come to rest again
		CarControllerComponent controller = CarControllerComponent.Cast(s_Vehicle.FindComponent(CarControllerComponent));
		if (controller)
			controller.SetPersistentHandBrake(false);
		s_bAuto = words[0] == "a";
		if (s_bAuto)
			s_iGear = Math.Max(simulation.GetGear(), 2);
		else
			s_iGear = words[0].ToInt();
		s_fThrottle = words[1].ToFloat();
		s_fSteering = words[2].ToFloat();
		s_fBrake = words[3].ToFloat();
		if (!s_bDriving)
			GetGame().GetCallqueue().CallLater(DriveStep, 0, true);
		s_bDriving = true;
		return "ok";
	}

	protected static void DriveStep()
	{
		if (!s_Vehicle)
			return;
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
		if (!simulation || !simulation.IsValid())
			return;
		if (!simulation.EngineIsOn())
			simulation.EngineStart();
		float rpm = simulation.EngineGetRPM();
		s_fShift -= 0.016;
		if (s_bAuto && s_fShift <= 0)
		{
			if (rpm > 2250 && s_iGear < 8)
			{
				s_iGear++;
				s_fShift = 1;
			}
			else if (rpm < 1100 && s_iGear > 2)
			{
				s_iGear--;
				s_fShift = 1;
			}
		}
		simulation.SetGear(s_iGear);
		simulation.SetClutch(Math.Clamp((rpm - 900) / 500, 0, 1));
		simulation.SetThrottle(s_fThrottle);
		simulation.SetSteering(s_fSteering);
		simulation.SetBreak(s_fBrake, false);
	}

	protected static IEntity s_User;
	//! "name value [name value ...]": sets animation signals of the vehicle; one name alone reads it
	protected string Signal(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(s_Vehicle.FindComponent(SignalsManagerComponent));
		if (words.Count() < 2)
		{
			int index = -1;
			if (!words.IsEmpty())
				index = signals.FindSignal(words[0]);
			if (index < 0)
				return "no such signal";
			return signals.GetSignalValue(index).ToString();
		}
		for (int i = 0; i + 1 < words.Count(); i += 2)
			signals.SetSignalValue(signals.AddOrFindSignal(words[i]), words[i + 1].ToFloat());
		return "ok";
	}

	protected static ref array<IEntity> s_aNear;

	protected static ResourceName s_sSoldier = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et";

	protected IEntity SpawnSoldier(vector position)
	{
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = position;
		IEntity soldier = GetGame().SpawnEntityPrefab(Resource.Load(s_sSoldier), GetGame().GetWorld(), params);
		s_aSpawned.Insert(soldier);
		return soldier;
	}

	//! Default crew in every seat, like "fill" in the Game Master
	protected string Fill()
	{
		if (!s_Vehicle)
			return "no vehicle";

		SCR_BaseCompartmentManagerComponent manager = SCR_BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(SCR_BaseCompartmentManagerComponent));
		array<ECompartmentType> types = {ECompartmentType.PILOT, ECompartmentType.TURRET, ECompartmentType.CARGO};
		return manager.SpawnDefaultOccupants(types).ToString();
	}

	//! "seat [door]": lists the seats without a number; puts a new soldier into a seat, through a door if one is given
	protected string Crew(string arg)
	{
		if (!s_Vehicle)
			return "no vehicle";
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return "no seats";
		array<BaseCompartmentSlot> slots = {};
		manager.GetCompartments(slots);
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.IsEmpty())
		{
			string text;
			foreach (int i, BaseCompartmentSlot slot : slots)
			{
				text += i.ToString() + " " + slot.GetCompartmentName() + " type " + typename.EnumToString(ECompartmentType, slot.GetType()) + " occupant " + slot.GetOccupant();
				if (slot.GetOccupant())
					text += " at " + s_Vehicle.CoordToLocal(slot.GetOccupant().GetOrigin()).ToString();
				text += "\n";
			}
			return text;
		}
		int index = words[0].ToInt();
		if (index >= slots.Count())
			return "no such seat";
		int door = -1;
		if (words.Count() > 1)
			door = words[1].ToInt();
		s_User = SpawnSoldier(s_Vehicle.CoordToParent("-2.2 0 0.3"));
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		return access.GetInVehicle(s_Vehicle, slots[index], door < 0, door, ECloseDoorAfterActions.CLOSE_DOOR, true).ToString();
	}

	//! Terrain, or the height of the vehicle in test worlds whose floor is an object
	protected float GroundY(vector position)
	{
		float y = GetGame().GetWorld().GetSurfaceY(position[0], position[2]);
		if (s_Vehicle && y < s_Vehicle.GetOrigin()[1] - 100)
			return s_Vehicle.GetOrigin()[1];

		return y;
	}

	//! "x y z": a soldier on foot at this point of the vehicle
	protected string User(string arg)
	{
		if (!s_Vehicle)
			return "no vehicle";
		vector position = s_Vehicle.CoordToParent(arg.ToVector());
		position[1] = GroundY(position);
		if (!s_User)
			s_User = SpawnSoldier(position);
		else
			s_User.SetOrigin(position);
		return position.ToString();
	}

	//! "in seat door", "out door", "turnout 0/1" for the soldier at the vehicle, with animations; without arguments: state
	protected string Seat(string arg)
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		array<string> words = {};
		arg.Split(" ", words, true);
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent));
		string text;
		if (words.Count() > 2 && words[0] == "in")
		{
			array<BaseCompartmentSlot> slots = {};
			manager.GetCompartments(slots);
			int door = words[2].ToInt();
			text = "access " + access.CanAccessDoor(s_Vehicle, manager, door) + " via door " + access.CanGetInVehicleViaDoor(s_Vehicle, manager, door) + " done " + access.GetInVehicle(s_Vehicle, slots[words[1].ToInt()], false, door, ECloseDoorAfterActions.CLOSE_DOOR, false) + " ";
		}
		if (words.Count() > 1 && words[0] == "out" && access.IsInCompartment())
			text = "can " + access.CanGetOutVehicle() + " via door " + access.CanGetOutVehicleViaDoor(words[1].ToInt()) + " done " + access.GetOutVehicle(EGetOutType.ANIMATED, words[1].ToInt(), ECloseDoorAfterActions.CLOSE_DOOR, false) + " ";
		if (words.Count() > 1 && words[0] == "turnout")
			text = "done " + access.TurnOut(words[1] == "1") + " ";
		text += "inside " + access.IsInCompartment() + " getting in " + access.IsGettingIn() + " out " + access.IsGettingOut();
		BaseCompartmentSlot slot = access.GetCompartment();
		if (slot)
			text += " " + slot.GetCompartmentName() + " can turn out " + slot.CanTurnOut() + " turned out " + slot.IsOccupantTurnedOut();
		return text + " at " + s_Vehicle.CoordToLocal(s_User.GetOrigin());
	}

	//! Every action point of the vehicle with its actions, asked as if the soldier looked at that point
	protected string Look()
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		s_aNear = {};
		GetGame().GetWorld().QueryEntitiesBySphere(s_Vehicle.GetOrigin(), 60, AddNear);
		string text;
		foreach (IEntity entity : s_aNear)
		{
			array<UserActionContext> contexts = {};
			ActionsManagerComponent.Cast(entity.FindComponent(ActionsManagerComponent)).GetContextList(contexts);
			foreach (UserActionContext context : contexts)
			{
				array<BaseUserAction> actions = {};
				context.GetActionsList(actions);
				text += context.GetContextName() + " " + s_Vehicle.CoordToLocal(context.GetOrigin()) + " radius " + context.GetRadius() + "\n";
				foreach (BaseUserAction action : actions)
				{
					action.SetActiveContext(context);
					// the game looks the door up only for the player's own soldier
					SCR_CompartmentUserAction seat = SCR_CompartmentUserAction.Cast(action);
					if (seat && seat.GetCompartmentSlot())
						seat.SetCompartmentDoorInfoIndex(seat.GetCompartmentSlot().PickDoorIndexForPoint(context.GetOrigin()));
					bool allowed = action.CanBePerformed(s_User);
					text += "   " + action.Type() + " '" + action.GetActionName() + "' shown " + action.CanBeShown(s_User) + " allowed " + allowed;
					if (!allowed)
						text += " because " + action.GetCannotPerformReason();
					if (seat)
					{
						text += " door " + seat.GetCompartmentDoorInfoIndex();
						seat.SetCompartmentDoorInfoIndex(-1);
					}
					text += "\n";
				}
			}
		}
		return text;
	}

	//! "0/1": all lights off or on; names: these on
	protected string Lights(string arg)
	{
		BaseLightManagerComponent lights = BaseLightManagerComponent.Cast(s_Vehicle.FindComponent(BaseLightManagerComponent));
		if (!lights)
			return "no lights";
		string text;
		for (int i = 0; i < 32; i++)
		{
			string kind = typename.EnumToString(ELightType, i);
			if (kind.IsEmpty() || kind.Contains("unknown"))
				continue;
			if (arg == "0" || arg == "1")
				lights.SetLightsState(i, arg == "1");
			else if (arg.Contains(kind))
				lights.SetLightsState(i, true);
			text += kind + "=" + lights.GetLightsState(i) + " ";
		}
		array<BaseLightSlot> slots = {};
		lights.GetLights(slots);
		return text + " lights " + slots.Count();
	}

	//! "tape 0/1" plate covered
	protected string Mark(string arg)
	{
		Andx_TrailersMarkingsComponent markings = Andx_TrailersMarkingsComponent.Cast(s_Vehicle.FindComponent(Andx_TrailersMarkingsComponent));
		if (!markings)
			return "no markings";
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.Count() > 1 && words[0] == "tape")
			markings.SetPlateTaped(words[1] == "1");
		return "taped " + markings.IsPlateTaped();
	}

	//------------------------------------------------------------------------------------------------
	//! "zone share" sets a hit zone, "all 0" destroys; without arguments: list
	protected string Health(string arg)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(s_Vehicle.FindComponent(SCR_DamageManagerComponent));
		if (!damage)
			return "no damage manager";
		array<string> words = {};
		arg.Split(" ", words, true);
		array<HitZone> zones = {};
		damage.GetAllHitZones(zones);
		string text = typename.EnumToString(EDamageState, damage.GetState()) + "\n";
		foreach (HitZone zone : zones)
		{
			if (words.Count() > 1 && (zone.GetName() == words[0]))
				zone.SetHealthScaled(words[1].ToFloat());
			text += zone.GetName() + " " + zone.GetHealthScaled() + " of " + zone.GetMaxHealth() + "\n";
		}
		if (words.Count() > 0 && words[0] == "all")
			damage.SetHealthScaled(words[1].ToFloat());
		return text;
	}

	//! Puts a repair kit into the hand of the test soldier: without one the game hides every repair. Also counts the kits in the vehicle
	protected string Kit()
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		int kits;
		array<IEntity> items = {};
		InventoryStorageManagerComponent load = InventoryStorageManagerComponent.Cast(s_Vehicle.FindComponent(InventoryStorageManagerComponent));
		if (load)
			load.GetItems(items);
		foreach (IEntity item : items)
		{
			if (item.FindComponent(SCR_SupportStationGadgetComponent))
				kits++;
		}
		InventoryStorageManagerComponent pockets = InventoryStorageManagerComponent.Cast(s_User.FindComponent(InventoryStorageManagerComponent));
		SCR_GadgetManagerComponent gadgets = SCR_GadgetManagerComponent.GetGadgetManager(s_User);
		if (!pockets || !gadgets)
			return "the soldier has no pockets";
		IEntity held = gadgets.GetHeldGadget();
		if (!held)
		{
			items.Clear();
			pockets.GetItems(items);
			foreach (IEntity item : items)
			{
				if (item.FindComponent(SCR_SupportStationGadgetComponent) && item.GetPrefabData().GetPrefabName().Contains("RepairKit"))
					gadgets.SetGadgetMode(item, EGadgetMode.IN_HAND);
			}
			if (!gadgets.GetHeldGadget())
				pockets.TrySpawnPrefabToStorage("{33B2DFDCD0EBA3DB}Prefabs/Items/Equipment/Kits/RepairKit_01/RepairKit_01_wrench.et");
		}
		return "kits in the vehicle " + kits + ", in hand " + gadgets.GetHeldGadget();
	}

	//! The player takes over the test soldier and sees through their eyes; the free camera ends
	protected string Me()
	{
		PlayerController player = GetGame().GetPlayerController();
		if (!player || !s_User)
			return "no player or soldier";
		s_aCamera = null;
		GetGame().GetCallqueue().Remove(CameraStep);
		player.SetControlledEntity(s_User);
		return player.GetControlledEntity().ToString() + " camera " + GetGame().GetCameraManager().CurrentCamera();
	}

	//! "name part": positions of matching bones of every occupant and of the vehicle, in vehicle space
	protected string Bones(string part)
	{
		if (!s_Vehicle)
			return "no vehicle";
		array<IEntity> entities = {s_Vehicle};
		array<BaseCompartmentSlot> slots = {};
		BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent)).GetCompartments(slots);
		foreach (BaseCompartmentSlot slot : slots)
		{
			if (slot.GetOccupant())
				entities.Insert(slot.GetOccupant());
		}
		string text;
		foreach (int i, IEntity entity : entities)
		{
			array<string> names = {};
			entity.GetAnimation().GetBoneNames(names);
			foreach (string name : names)
			{
				if (!name.Contains(part))
					continue;
				vector mat[4];
				entity.GetAnimation().GetBoneMatrix(entity.GetAnimation().GetBoneIndex(name), mat);
				text += i.ToString() + " " + name + " " + s_Vehicle.CoordToLocal(entity.CoordToParent(mat[3])).ToString() + " up " + s_Vehicle.VectorToLocal(entity.VectorToParent(mat[1])).ToString() + " forward " + s_Vehicle.VectorToLocal(entity.VectorToParent(mat[2])).ToString() + "\n";
			}
		}
		return text;
	}

	//! "aim yaw pitch | base yaw | fire 0/1 | ads 0/1 | reload", or nothing: state of the gun whose seat the soldier has
	protected string Gun(string arg)
	{
		if (!s_User)
			return "no soldier";
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		if (!access || !access.GetCompartment())
			return "not seated";
		TurretControllerComponent turret = TurretControllerComponent.Cast(access.GetCompartment().GetController());
		if (!turret)
			return "no gun at this seat";
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.Count() > 2 && words[0] == "aim")
			turret.SetAimingAngles(words[1].ToFloat() * Math.DEG2RAD, words[2].ToFloat() * Math.DEG2RAD);
		if (words.Count() > 1 && words[0] == "fire")
			turret.SetFireWeaponWanted(words[1] == "1");
		if (words.Count() > 1 && words[0] == "ads")
			turret.SetWeaponADS(words[1] == "1");
		if (words.Count() > 0 && words[0] == "reload")
		{
			array<IEntity> belts = {};
			SCR_UniversalInventoryStorageComponent store = SCR_UniversalInventoryStorageComponent.Cast(s_Vehicle.FindComponent(SCR_UniversalInventoryStorageComponent));
			if (!store || store.GetAll(belts) == 0)
				return "no belts";
			return belts.Count().ToString() + " belts, reload " + turret.DoReloadWeaponWith(belts[0]);
		}
		if (words.Count() > 1 && words[0] == "base")
			turret.GetTurretComponent().SetBaseRotation(words[1].ToFloat());
		BaseWeaponManagerComponent weapons = turret.GetWeaponManager();
		vector mat[4];
		string text = "base " + turret.GetTurretComponent().HasMoveableBase() + " " + turret.GetTurretComponent().GetBaseRotation() + " aim " + turret.GetTurretComponent().GetAimingRotation() + " ads " + turret.IsWeaponADS() + " " + typename.EnumToString(ETurretReloadState, turret.GetReloadingState());
		if (weapons.GetCurrentMuzzleTransform(mat))
			text += " muzzle " + s_Vehicle.CoordToLocal(mat[3]) + " direction " + s_Vehicle.VectorToLocal(mat[2]);
		if (weapons.GetCurrentSlot() && weapons.GetCurrentSlot().GetCurrentMuzzle())
			text += " rounds " + weapons.GetCurrentSlot().GetCurrentMuzzle().GetAmmoCount();
		GetGame().GetWorld().GetCurrentCamera(mat);
		return text + " camera " + s_Vehicle.CoordToLocal(mat[3]) + " looks " + s_Vehicle.VectorToLocal(mat[2]);
	}

	protected static string s_sAction;
	protected static float s_fAction, s_fActionTime;

	//! "action value seconds" holds an input as a player's key or mouse does; "part" lists the actions with this in their name
	protected string Input(string arg)
	{
		InputManager input = GetGame().GetInputManager();
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.Count() < 3)
		{
			string text;
			for (int i = 0, count = input.GetActionCount(); i < count; i++)
			{
				if (input.GetActionName(i).Contains(arg))
					text += input.GetActionName(i) + " ";
			}
			return text;
		}
		s_sAction = words[0];
		s_fAction = words[1].ToFloat();
		s_fActionTime = words[2].ToFloat() + System.GetTickCount() * 0.001;
		GetGame().GetCallqueue().CallLater(InputStep, 0, true);
		return "ok";
	}

	protected static vector s_vWalk;
	protected static float s_fWalkStart;
	protected static float s_fWalkEnd;

	//! "x y z dx dz seconds [crouch]" in vehicle space: puts the soldier there and lets him walk in this direction, to see what stops him. "seat" prints where he is
	protected string Walk(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 6)
			return "no vehicle or too few values";

		vector position = s_Vehicle.CoordToParent(Vector(words[0].ToFloat(), words[1].ToFloat(), words[2].ToFloat()));
		if (s_User) // a new one each time: whoever stands on the truck is its child and cannot be moved with SetOrigin
			SCR_EntityHelper.DeleteEntityAndChildren(s_User);
		s_User = SpawnSoldier(position);
		CharacterControllerComponent controller = CharacterControllerComponent.Cast(s_User.FindComponent(CharacterControllerComponent));
		if (controller && words.Count() > 6)
			controller.SetStanceChange(ECharacterStanceChange.STANCECHANGE_TOCROUCH);

		s_vWalk = s_Vehicle.VectorToParent(Vector(words[3].ToFloat(), 0, words[4].ToFloat())).Normalized();
		s_fWalkStart = System.GetTickCount() * 0.001 + 1; // first he has to stand
		s_fWalkEnd = s_fWalkStart + words[5].ToFloat();
		GetGame().GetCallqueue().Remove(WalkStep);
		GetGame().GetCallqueue().CallLater(WalkStep, 0, true);
		return "ok";
	}

	protected static void WalkStep()
	{
		if (System.GetTickCount() * 0.001 < s_fWalkStart)
			return;

		CharacterControllerComponent controller;
		if (s_User)
			controller = CharacterControllerComponent.Cast(s_User.FindComponent(CharacterControllerComponent));
		bool ends = System.GetTickCount() * 0.001 > s_fWalkEnd;
		if (controller && ends)
			controller.SetMovement(0, vector.Zero);
		else if (controller)
			controller.SetMovement(1, s_vWalk);
		if (ends || !controller)
			GetGame().GetCallqueue().Remove(WalkStep);
	}

	protected static void InputStep()
	{
		if (System.GetTickCount() * 0.001 > s_fActionTime)
			GetGame().GetCallqueue().Remove(InputStep);
		else
			GetGame().GetInputManager().SetActionValue(s_sAction, s_fAction);
	}

	//! "name part": place and angles of matching bones of every attached part, in vehicle space
	protected string Detach(string slotName)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(s_Vehicle.FindComponent(SlotManagerComponent));
		EntitySlotInfo slot = slots.GetSlotByName(slotName);
		if (!slot || !slot.GetAttachedEntity())
			return "nothing in this slot";
		SCR_EntityHelper.DeleteEntityAndChildren(slot.GetAttachedEntity());
		return "removed " + slotName;
	}

	//! Positions of the bones of attached parts
	protected string Parts(IEntity parent, string part)
	{
		if (!parent)
			return "no vehicle";
		string text;
		for (IEntity child = parent.GetChildren(); child; child = child.GetSibling())
		{
			if (part == "list") // every attached entity: prefab, model, visible or not
			{
				string model = "no model";
				if (child.GetVObject())
					model = child.GetVObject().GetResourceName();
				text += FilePath.StripPath(EntityUtils.GetEntityPrefabName(child)) + " " + FilePath.StripPath(model) + " visible " + ((child.GetFlags() & EntityFlags.VISIBLE) != 0) + " at " + child.GetLocalTransformAxis(3).ToString() + "\n";
				continue;
			}
			array<string> names = {};
			if (child.GetAnimation())
				child.GetAnimation().GetBoneNames(names);
			foreach (string name : names)
			{
				if (!name.Contains(part) || ChimeraCharacter.Cast(child))
					continue;
				vector bone[4], world[4], place[4], root[4], result[4];
				child.GetAnimation().GetBoneMatrix(child.GetAnimation().GetBoneIndex(name), bone);
				child.GetWorldTransform(world);
				Math3D.MatrixMultiply4(world, bone, place);
				s_Vehicle.GetWorldTransform(root);
				Math3D.MatrixInvMultiply4(root, place, result);
				text += name + " " + result[3].ToString() + " angles " + Math3D.MatrixToAngles(result).ToString() + "\n";
			}
			text += Parts(child, part);
		}
		return text;
	}

	//! "pick" takes the vehicles of every mod, to drive the truck as well
	protected bool AddVehicle(IEntity entity)
	{
		if (Vehicle.Cast(entity))
			s_aNear.Insert(entity);
		return true;
	}

	protected bool AddNear(IEntity entity)
	{
		if (entity.GetPrefabData() && entity.GetPrefabData().GetPrefabName().Contains("Wheeled/Trailers/") && entity.FindComponent(ActionsManagerComponent))
			s_aNear.Insert(entity);
		return true;
	}

	//! Lists the menu actions of the vehicle and its loose parts for the soldier, or performs one of them
	protected string Actions(int perform)
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		s_aNear = {};
		GetGame().GetWorld().QueryEntitiesBySphere(s_Vehicle.GetOrigin(), 60, AddNear);
		string text;
		int number;
		foreach (IEntity entity : s_aNear)
		{
			array<BaseUserAction> actions = {};
			ActionsManagerComponent.Cast(entity.FindComponent(ActionsManagerComponent)).GetActionsList(actions);
			foreach (BaseUserAction action : actions)
			{
				if (perform < 0)
					text += number.ToString() + " " + action.Type().ToString() + " '" + action.GetActionName() + "' shown " + action.CanBeShown(s_User).ToString() + " allowed " + action.CanBePerformed(s_User).ToString() + " " + action.GetCannotPerformReason() + "\n";
				else if (perform == number)
				{
					ScriptedUserAction scripted = ScriptedUserAction.Cast(action);
					if (!scripted)
						return "cannot be started by a script: " + action.Type().ToString();
					// the game looks the door up only for the player's own soldier
					SCR_CompartmentUserAction seat = SCR_CompartmentUserAction.Cast(action);
					int door = -1;
					if (seat && seat.GetCompartmentSlot())
					{
						door = seat.GetCompartmentSlot().PickDoorIndexForPoint(s_User.GetOrigin() + "0 1.5 0");
						seat.SetCompartmentDoorInfoIndex(door);
					}
					scripted.PerformAction(entity, s_User);
					return "performed " + action.Type().ToString() + " door " + door;
				}
				number++;
			}
		}
		return text;
	}


	protected static ref array<float> s_aCamera;

	//! "x y z  tx ty tz [fov]": holds the camera at a point of the vehicle, looking at another one
	protected string Camera(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.Count() < 6)
			return "too few values";
		bool running = s_aCamera != null;
		s_aCamera = {};
		foreach (string word : words)
			s_aCamera.Insert(word.ToFloat());
		if (!running)
			GetGame().GetCallqueue().CallLater(CameraStep, 0, true);
		return "ok";
	}

	protected static void CameraStep()
	{
		if (!s_Vehicle || !s_aCamera)
			return;
		BaseWorld world = s_Vehicle.GetWorld();
		vector from = s_Vehicle.CoordToParent(Vector(s_aCamera[0], s_aCamera[1], s_aCamera[2]));
		vector to = s_Vehicle.CoordToParent(Vector(s_aCamera[3], s_aCamera[4], s_aCamera[5]));
		vector mat[4];
		Math3D.DirectionAndUpMatrix(vector.Direction(from, to).Normalized(), vector.Up, mat);
		mat[3] = from;
		// the Game Master's camera moves itself and would undo the change below
		SCR_ManualCamera manual = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (manual)
		{
			manual.SetWorldTransform(mat);
			if (s_aCamera.Count() > 6)
				manual.SetVerticalFOV(s_aCamera[6]);
			return;
		}

		int camera = world.GetCurrentCameraId();
		world.SetCameraEx(camera, mat);
		world.SetCameraNearPlane(camera, 0.02);
		if (s_aCamera.Count() > 6)
			world.SetCameraVerticalFOV(camera, s_aCamera[6]);
	}

	//! "x y z x y z" in the space of the vehicle: what a line between the two points hits first
	protected string Trace(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 6)
			return "no vehicle or too few values";

		TraceParam trace = new TraceParam();
		trace.Start = s_Vehicle.CoordToParent(Vector(words[0].ToFloat(), words[1].ToFloat(), words[2].ToFloat()));
		trace.End = s_Vehicle.CoordToParent(Vector(words[3].ToFloat(), words[4].ToFloat(), words[5].ToFloat()));
		trace.Flags = TraceFlags.ENTS;
		float share = s_Vehicle.GetWorld().TraceMove(trace, null);
		if (share >= 1)
			return "nothing";
		return trace.ColliderName + " at " + s_Vehicle.CoordToLocal(vector.Lerp(trace.Start, trace.End, share));
	}

	protected string Report()
	{
		if (!s_Vehicle)
			return "no vehicle";
		vector mins, maxs;
		s_Vehicle.GetBounds(mins, maxs);
		string text = "class " + s_Vehicle.Type().ToString() + "\norigin " + s_Vehicle.GetOrigin().ToString() + " angles " + s_Vehicle.GetYawPitchRoll().ToString() + "\nbounds " + mins.ToString() + " " + maxs.ToString();
		Physics physics = s_Vehicle.GetPhysics();
		if (physics)
			text += "\nmass " + physics.GetMass().ToString() + " centre " + physics.GetCenterOfMass().ToString() + " speed " + physics.GetVelocity().ToString();
		else
			text += "\nno physics";
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
		if (simulation)
		{
			text += "\nsimulation valid " + simulation.IsValid().ToString() + " wheels " + simulation.WheelCount().ToString() + " rpm " + simulation.EngineGetRPM().ToString() + " gear " + simulation.GetGear().ToString() + " km/h " + simulation.GetSpeedKmh().ToString();
			for (int i = 0; i < simulation.WheelCount(); i++)
				text += "\nwheel " + i.ToString() + " contact " + simulation.WheelHasContact(i).ToString() + " mass " + simulation.WheelGetMass(i).ToString();
		}
		else
			text += "\nno simulation";
		IEntity child = s_Vehicle.GetChildren();
		while (child)
		{
			string name;
			if (child.GetPrefabData())
				name = child.GetPrefabData().GetPrefabName();
			text += "\nchild " + name + " " + s_Vehicle.CoordToLocal(child.GetOrigin()).ToString();
			child = child.GetSibling();
		}
		return text;
	}
}
