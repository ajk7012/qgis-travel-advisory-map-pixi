<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.34" styleCategories="Symbology|MapTips">
  <renderer-v2 type="categorizedSymbol" attr="disagreement" symbollevels="0" enableorderby="0" forceraster="0">
    <categories>
      <category render="true" symbol="0" value="0" label="0 - Governments agree"/><category render="true" symbol="1" value="1" label="1 - Small disagreement"/><category render="true" symbol="2" value="2" label="2 - Major disagreement"/><category render="true" symbol="3" value="3" label="3 - Extreme disagreement"/>
    </categories>
    <symbols>
      
        <symbol name="0" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#f7f7f7"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
        <symbol name="1" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#fee08b"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
        <symbol name="2" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#f46d43"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
        <symbol name="3" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#a50026"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
    </symbols>
  </renderer-v2>
  <mapTip>[% "popup_html" %]</mapTip>
</qgis>
