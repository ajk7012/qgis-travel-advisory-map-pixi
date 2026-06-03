<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.34" styleCategories="Symbology|MapTips">
  <renderer-v2 type="categorizedSymbol" attr="canada_level" symbollevels="0" enableorderby="0" forceraster="0">
    <categories>
      <category render="true" symbol="0" value="1" label="1 - Normal precautions"/><category render="true" symbol="1" value="2" label="2 - Increased / high caution"/><category render="true" symbol="2" value="3" label="3 - Reconsider / avoid non-essential"/><category render="true" symbol="3" value="4" label="4 - Do not travel / avoid all travel"/>
    </categories>
    <symbols>
      
        <symbol name="0" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#2ca25f"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
        <symbol name="1" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#ffe066"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
        <symbol name="2" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#fdae61"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
        <symbol name="3" alpha="0.8" type="fill">
          <layer class="SimpleFill" enabled="1" pass="0">
            <prop k="color" v="#d7191c"/>
            <prop k="outline_color" v="#555555"/>
            <prop k="outline_width" v="0.15"/>
            <prop k="outline_width_unit" v="MM"/>
          </layer>
        </symbol>
    </symbols>
  </renderer-v2>
  <mapTip>[% "popup_html" %]</mapTip>
</qgis>
