package lab.ethercraft;
import me.ryanhamshire.GriefPrevention.*;
import org.bukkit.*;
import org.bukkit.block.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.plugin.java.JavaPlugin;

// Only in the disposable localhost fixture. No production claims or identities.
public final class ProtectionProbe extends JavaPlugin implements Listener {
    private GriefPrevention gp;
    private World world;
    private Claim claim;
    private Block first, second, outside;
    private Block[] doors;
    private Location low, high;
    private java.util.UUID owner;
    @Override public void onEnable() {
        gp=(GriefPrevention)Bukkit.getPluginManager().getPlugin("GriefPrevention");
        require(gp!=null && gp.isEnabled(),"GP disabled");
        require(gp.config_claims_lockWoodenDoors && gp.config_claims_lockTrapDoors && gp.config_claims_lockFenceGates,"lock config false");
        Bukkit.getPluginManager().registerEvents(this,this);
    }
    private static void require(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    @EventHandler(priority=EventPriority.MONITOR) public void join(PlayerJoinEvent e){
        Player p=e.getPlayer();
        if(!p.getName().equals("LabOwner")&&!p.getName().equals("LabVisitor"))return;
        Bukkit.getScheduler().runTask(this,()->{
            try {
                require(p.isOnline()&&!p.isOp(),"not ordinary online player");
                p.setGameMode(GameMode.SURVIVAL);
                p.addAttachment(this,"griefprevention.createclaims",true);
                require(!p.hasPermission("griefprevention.ignoreclaims"),"unexpected bypass permission");
                if(p.getName().equals("LabOwner"))owner(p);else visitor(p);
            }catch(Throwable t){getLogger().severe("GP_PROBE_FAIL "+p.getName()+": "+t);t.printStackTrace();}
        });
    }
    private PlayerInteractEvent click(Player p, Block b, Material m){
        ItemStack item=m==Material.AIR?null:new ItemStack(m);
        p.getInventory().setItemInMainHand(item);
        PlayerInteractEvent e=new PlayerInteractEvent(p,Action.RIGHT_CLICK_BLOCK,item,b,BlockFace.UP,EquipmentSlot.HAND);
        Bukkit.getPluginManager().callEvent(e);
        return e;
    }
    private void owner(Player p){
        world=p.getWorld();
        require(gp.claimsEnabledForWorld(world),"claims disabled in fixture world");
        owner=p.getUniqueId();
        int x=world.getSpawnLocation().getBlockX()+32,z=world.getSpawnLocation().getBlockZ()+32,y=150;
        first=world.getBlockAt(x,y,z);second=world.getBlockAt(x+11,y,z+11);outside=world.getBlockAt(x-3,y,z-3);
        for(Block b:new Block[]{first,second,outside})b.setType(Material.STONE,false);
        PlayerData data=gp.dataStore.getPlayerData(owner);
        data.setAccruedClaimBlocks(1000);
        click(p,first,Material.GOLDEN_SHOVEL);click(p,second,Material.GOLDEN_SHOVEL);
        claim=gp.dataStore.getClaimAt(first.getLocation(),true,null);
        require(claim!=null && owner.equals(claim.getOwnerID()) && claim.getArea()>=100,"owner shovel did not create intended claim");
        low=claim.getLesserBoundaryCorner().clone();high=claim.getGreaterBoundaryCorner().clone();
        getLogger().info("GP_PROBE_PASS owner created claim via listener");
        doors=new Block[]{world.getBlockAt(x+3,y+1,z+3),world.getBlockAt(x+4,y+1,z+3),world.getBlockAt(x+5,y+1,z+3)};
        Material[] mats={Material.OAK_DOOR,Material.OAK_TRAPDOOR,Material.OAK_FENCE_GATE};
        for(int i=0;i<doors.length;i++){
            doors[i].setType(mats[i],false);
            require(gp.dataStore.getClaimAt(doors[i].getLocation(),false,null)==claim,"fixture block outside claim");
            require(click(p,doors[i],Material.AIR).useInteractedBlock()!=Event.Result.DENY,"owner denied "+mats[i]);
            getLogger().info("GP_PROBE_PASS owner allowed "+mats[i]);
        }
        click(p, first, Material.GOLDEN_SHOVEL);
        require(data.claimResizing==claim,"owner resize not allowed");
        data.claimResizing=null;data.lastShovelLocation=null;
        getLogger().info("GP_PROBE_OWNER_OK");
    }
    // Compare actual integer claim boundaries rather than Location.equals()
    // (which also includes floating coordinates, pitch and yaw).
    private boolean sameFootprint(Location lo,Location hi){
        Location a=claim.getLesserBoundaryCorner(),b=claim.getGreaterBoundaryCorner();
        return lo.getWorld()==a.getWorld() && hi.getWorld()==b.getWorld() &&
            lo.getBlockX()==a.getBlockX() && lo.getBlockZ()==a.getBlockZ() &&
            hi.getBlockX()==b.getBlockX() && hi.getBlockZ()==b.getBlockZ();
    }
    private void visitor(Player p){
        require(claim!=null && !owner.equals(p.getUniqueId()) && p.getWorld()==world,"invalid visitor fixture");
        PlayerData data=gp.dataStore.getPlayerData(p.getUniqueId());
        data.setAccruedClaimBlocks(1000);
        Location beforeDoorsLow=claim.getLesserBoundaryCorner(),beforeDoorsHigh=claim.getGreaterBoundaryCorner();
        getLogger().info("GP_PROBE_SNAPSHOT visitor join="+beforeDoorsLow+".."+beforeDoorsHigh);
        for(Block b:doors){
            require(click(p,b,Material.AIR).useInteractedBlock()==Event.Result.DENY,"visitor allowed "+b.getType());
            getLogger().info("GP_PROBE_PASS visitor denied "+b.getType());
        }
        require(sameFootprint(beforeDoorsLow,beforeDoorsHigh)&&beforeDoorsLow.getBlockY()==claim.getLesserBoundaryCorner().getBlockY()&&beforeDoorsHigh.getBlockY()==claim.getGreaterBoundaryCorner().getBlockY(),"visitor door changed claim boundaries");
        require(sameFootprint(low,high),"claim footprint changed before visitor shovel");
        getLogger().info("GP_PROBE_SNAPSHOT original="+low+".."+high+" current="+claim.getLesserBoundaryCorner()+".."+claim.getGreaterBoundaryCorner());
        Location beforeLow=claim.getLesserBoundaryCorner(),beforeHigh=claim.getGreaterBoundaryCorner();
        click(p,first,Material.GOLDEN_SHOVEL);
        require(data.claimResizing==null,"visitor entered owner resize mode");
        getLogger().info("GP_PROBE_SNAPSHOT after corner="+claim.getLesserBoundaryCorner()+".."+claim.getGreaterBoundaryCorner());
        require(sameFootprint(beforeLow,beforeHigh),"visitor corner click modified footprint");
        click(p,outside,Material.GOLDEN_SHOVEL);
        getLogger().info("GP_PROBE_SNAPSHOT after outside="+claim.getLesserBoundaryCorner()+".."+claim.getGreaterBoundaryCorner());
        require(owner.equals(claim.getOwnerID()) && sameFootprint(beforeLow,beforeHigh),"visitor modified claim footprint or owner");
        require(beforeLow.getBlockY()==claim.getLesserBoundaryCorner().getBlockY() && beforeHigh.getBlockY()==claim.getGreaterBoundaryCorner().getBlockY(),"visitor changed claim depth");
        getLogger().info("GP_PROBE_PASS visitor shovel did not modify owner claim");
        getLogger().info("GP_PROBE_VISITOR_OK");
    }
}
