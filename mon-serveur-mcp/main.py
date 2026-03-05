from mcp.server.fastmcp import FastMCP
import os
import httpx

# Initialisation du serveur
mcp = FastMCP("Mon Assistant Mac")

@mcp.tool()
async def lister_telechargements():
    """Liste les fichiers dans le dossier Téléchargements du Mac."""
    path = os.path.expanduser("~/Downloads")
    fichiers = os.listdir(path)
    return f"Fichiers trouvés : {', '.join(fichiers[:10])} (limité aux 10 premiers)"

@mcp.tool()
async def recuperer_meteo(ville: str):
    """Récupère la météo actuelle (température et vent) pour une ville."""
    # 1. On cherche d'abord les coordonnées de la ville (Géocodage gratuit)
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={ville}&language=fr&format=json"
    
    async with httpx.AsyncClient() as client:
        geo_resp = await client.get(geo_url)
        geo_data = geo_resp.json()
        
        if not geo_data.get("results"):
            return f"Désolé, je ne trouve pas la ville : {ville}"
        
        #2. On récupère les coordonnées
        for result in geo_data["results"]:
            if result["name"].lower() == ville.lower():
                lat = result["latitude"]
                lon = result["longitude"]
                nom = result["name"]
                break
        if not lat or not lon:
            return f"Désolé, je ne trouve pas la ville : {ville}"

        # 3. On récupère la météo réelle
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        w_resp = await client.get(weather_url)
        w_data = w_resp.json()
        
        temp = w_data["current_weather"]["temperature"]
        wind = w_data["current_weather"]["windspeed"]
        
        return f"À {nom}, il fait actuellement {temp}°C avec un vent de {wind} km/h."

if __name__ == "__main__":
    mcp.run()