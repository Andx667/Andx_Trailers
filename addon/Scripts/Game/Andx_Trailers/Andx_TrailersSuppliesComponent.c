[ComponentEditorProps(category: "Andx/Trailers", description: "The supplies on the bed burn with the trailer")]
class Andx_TrailersSuppliesComponentClass : ScriptComponentClass
{
}

//! Store, loading and unloading are the game's own. Only the wreck needs help: without this the stacks would lie on it unharmed.
class Andx_TrailersSuppliesComponent : ScriptComponent
{
	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (!GetGame().InPlayMode())
			return;

		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(owner.FindComponent(SCR_DamageManagerComponent));
		if (damage)
			damage.GetOnDamageStateChanged().Insert(OnDamageStateChanged);
	}

	//------------------------------------------------------------------------------------------------
	//! Only the server empties the store. An empty stack hides itself with its collider, the game replicates that.
	protected void OnDamageStateChanged(EDamageState state)
	{
		if (state != EDamageState.DESTROYED || !Replication.IsServer())
			return;

		SCR_ResourceComponent resources = SCR_ResourceComponent.Cast(GetOwner().FindComponent(SCR_ResourceComponent));
		if (!resources)
			return;

		SCR_ResourceEncapsulator store = resources.GetEncapsulator(EResourceType.SUPPLIES);
		if (store && store.GetAggregatedResourceValue() > 0)
			store.RequestConsumtion(store.GetAggregatedResourceValue());
	}
}
