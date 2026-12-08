let ShipSelected = null


function OnselectShip(shipID){
    ShipSelected = shipID
    alert(shipID + " was clicked"); 

}


document.getElementById("shipsbuttons").addEventListener("click", function(e) {
    if(e.target) {
        OnselectShip(e.target.id);
    }

 });